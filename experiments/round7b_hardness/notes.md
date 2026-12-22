# Lane 7 — Round 7B: Hardness of SLP-compressed CA prediction

Status labels: `proved`, `independently reproduced`, `numerically supported`,
`conjectural`, `refuted`. Everything in this lane is exact finite
enumeration/boolean/integer arithmetic. No floating point, wall-clock timing,
or asymptotic exponent fitted to small sizes is used. External complexity
theorems are cited with explicit hypotheses and are not claimed as local
proofs.

## 0. Reproduction

```bash
python3 -m experiments.round7b_hardness.run_all
python3 -m pytest -q tests/test_round7b_hardness.py
```

Artifacts:

- `experiments/round7b_hardness/slp.py` — hash-consed binary-concatenation
  SLPs, point queries, bounded expansion, seed+padding and periodic builders.
- `experiments/round7b_hardness/ca_core.py` — binary and q-ary radius-one ring
  simulation, exact shrinking-window cone predictor, deterministic single-tape
  TM simulator, TM-to-CA local rule compiler.
- `experiments/round7b_hardness/circuits.py` — Boolean circuits, direct
  evaluation, straight-line circuit-to-TM compiler.
- `experiments/round7b_hardness/tiling.py` — Wang tiles, deterministic CA
  tableau tile set, validity check, bounded brute-force enumerator.
- `experiments/round7b_hardness/succinct.py` — descriptor circuits, truth
  table syntheses for small descriptors, bounded expansion/evaluation.
- `experiments/round7b_hardness/compressed_word.py` — DFA/monoid bottom-up SLP
  evaluation, moving-head sweep CA reduction, SLP description/seed wrapper.
- `experiments/round7b_hardness/periodic.py` — pure periodic ring collapse and
  orbit cycle-jump prediction.
- `experiments/round7b_hardness/reductions.py` — explicit reduction
  constructors and structured reduction catalogue.
- `experiments/round7b_hardness/theorems.py` — machine-readable models,
  theorem records, axes table.
- `experiments/round7b_hardness/checks.py` — bounded exact verification
  batteries.
- `experiments/round7b_hardness/run_all.py` — writes `data/results.json` and
  `manifest.json` with SHA-256.
- `experiments/round7b_hardness/claims.tsv` — claim ledger.

The committed results file has **16,941 exact checks with 0 failures**
(`checks.total_checks == 16941`, `checks.total_failures == 0`). The test file
asserts the key numbers and the manifest hash.

---

## 1. Question and short answer

We construct and verify explicit reductions for **SLP-compressed CA
prediction** from

1. Circuit Value Problem (CVP);
2. succinct circuits (succinct CVP);
3. tiling (deterministic CA tableaux and Wang tilings);
4. compressed word problems (SLP-compressed DFA/monoid membership and the
   cited PSPACE-complete compressed membership problem).

The axes that change the statement are kept separate:

- **fixed rule** vs **rule in input** (8-bit binary rule number, q-ary rule
  table, or a fixed universal q-ary rule);
- **unary** vs **binary** horizon `T`;
- **initial-row representation**: explicit polynomial row, pure periodic row,
  finite-seed-plus-periodic-background SLP row, arbitrary SLP row.

Short answer (details and hypotheses in Sections 3–5):

| row representation | unary `T` | binary `T` |
|---|---|---|
| explicit / polynomial row | P-complete (fixed Rule 110 cited; q-ary local reductions) | PSPACE-complete for fixed universal q-ary rule; binary Rule 110 conditional on `H110-ring` |
| SLP row (arbitrary, `N <= 2^(g-1)`) | P-complete (cone algorithm + explicit-row wrapper) | EXPTIME-complete for fixed universal q-ary rule; binary Rule 110 conditional on `H110-ring` |
| purely periodic row (period `p`) | P (cone; P-complete for arbitrary `p`) | PSPACE (p-ring simulation; P if `p = O(log input)`) |
| seed + repeated blank, exponential width | P (cone) | EXPTIME-complete (fixed universal q-ary rule) for seed+padding SLP row |
| constant row | P | P |

Key qualitative conclusions:

- **Unary `T` never gets harder under SLP compression**: the causal cone has
  width at most `2T+1`; SLP compression only changes point-query cost, not the
  polynomial class. This corrects any impression that an exponential SLP
  expansion automatically implies PSPACE/EXPTIME hardness.
- **Binary `T` raises the class by one exponential level** when the row is
  given by an SLP (or even by a finite seed plus exponentially many blank
  cells): SLP-row binary-`T` prediction is EXPTIME-complete for a fixed
  universal q-ary rule, while explicit-row binary-`T` prediction is in PSPACE.
  Consequently, reducing EXPTIME-complete succinct CVP to explicit-row
  binary-`T` prediction would imply `EXPTIME = PSPACE`; the exponential-width
  seed+padding row is essential.
- **Pure repetition does not create exponential workspace**: a purely
  periodic row reduces exactly to its `p`-cell ring, so its complexity stays
  at PSPACE (or P when `p = O(log input)`) even when `N` is exponential. A
  finite seed breaks translation symmetry and allows the read/write region to
  grow into the exponentially wide background; the seed+padding SLP has size
  `O(|seed| + log N)`.
- **Rule-in-input is not a free encoding of circuits in the binary radius-one
  model**: there are only 256 binary rule tables. The explicit circuit/tiling
  reductions here target q-ary radius-one CA with an explicit polynomial-size
  rule table (or a fixed universal q-ary rule); lifting to fixed binary
  radius-one needs a binary universal CA simulation (Rule 110), which is
  cited for unary `T` and stated conditionally for binary `T`.
- **General nondeterministic Wang tiling existence is not deterministic CA
  prediction**: explicit two-tile witness with identical south/east/west
  colours and different north colours admits two tilings with the same bottom
  boundary and different top outputs. Deterministic (upward-functional) tilings
  correspond exactly to CA trajectories.

---

## 2. Declared models and accounting

### 2.1 CA prediction variants

A radius-one CA on a ring of width `N` has alphabet `Sigma`, rule
`f: Sigma^3 -> Sigma`, and synchronous update
`x_{t+1}[i] = f(x_t[i-1], x_t[i], x_t[i+1])` with indices modulo `N`.
The prediction problem takes initial row `w`, target cell `i`, horizon `T`,
and asks for `x_T[i]`.

- **CA-B-fixed**: binary `Sigma={0,1}`, fixed `R in {0,...,255}`; rule
  convention `f_R(l,c,h) = (R >> (4l+2c+h)) & 1` (same as the reference
  calibration).
- **CA-B-input**: binary radius-one, 8-bit rule number `R` in input. There
  are only 256 possible tables; complexity is the union over fixed rules.
- **CA-q-input**: q-ary radius-one with alphabet size `q` and explicit rule
  table (`q^3` entries) in input. The local table for the TM simulator has
  size polynomial in the TM description.
- **CA-q-fixed**: fixed q-ary radius-one rule with constant alphabet and
  constant table, e.g. compiled from a fixed universal Turing machine by
  `tm_ca_rule_table` / `tm_ca_step_symbol`.

A q-ary CA can be viewed as a binary **block** CA with block width
`ceil_log2(q)`. Turning a block CA into a single-cell binary radius-one CA
requires a block-simulation gadget (standard for universal binary CAs, but not
implemented in this lane). For that reason explicit reductions here are for
q-ary rule-in-input / fixed q-ary rules, and fixed binary statements rely on
the cited Rule 110 results and hypothesis `H110-ring`.

### 2.2 Row representations

- **explicit / polynomial row**: `N` symbols written explicitly, `N`
  polynomial in input size.
- **SLP row**: hash-consed binary-concatenation grammar of `g` nodes
  (terminals included) generating `w` of length `N <= 2^(g-1)`. Point query
  by root-to-leaf descent visits at most `g` nodes. The bound
  `N <= 2^(g-1)` is tight on the self-concatenation chain (verified for
  `g=1..10`, checks `slp_bounds`).
- **purely periodic row**: `w = block^k`, `p=|block|`, `N=pk`, with the block
  of length `p` given explicitly (or `p` explicit). Includes repeated/simple
  rows such as `01` repeated or constant rows. A block that is itself only
  SLP-compressed still gives the p-ring reduction, but the p-ring simulation
  time depends on `p`, not on the compressed block size.
- **seed+padding row**: `w = seed || pad^(N-|seed|)`. The SLP built by
  `slp_seed_padding` has `O(|seed| + log N)` nodes; verified by point queries
  at `N=2^40` (82 nodes for a 6-bit seed, without expansion).

### 2.3 Horizon encodings

- **unary `T`**: input length at least `T` (e.g. `1^T`).
- **binary `T`**: input length at least `ceil_log2(T+1)`.

### 2.4 Input/output conventions for reductions

- Ring width `N` is part of the instance; `T` is exact horizon.
- TM simulation convention: a halting state is absorbing (`delta` leaves the
  tape unchanged forever). This makes "run to exact horizon `T`" well defined
  after halting. Reductions that decide acceptance arrange for the answer to
  be written to a designated cell (e.g. cell 0) before halting; the compiled
  circuit TM writes each gate to a fixed tape cell and the last gate is the
  designated output cell (`output_pos`).
- The sweep reduction for compressed words needs `N >= 2`; width 1 is
  degenerate because left and right ring neighbours coincide with the centre.
  Any larger width is handled by the local rule.

---

## 3. Proved local lemmas

### Lemma 1 (causal cone and exact work)

For any deterministic radius-one CA on a ring of width `N`, cell `(i,T)`
depends only on the initial arc

`B_T(i) = { i + d mod N : |d| <= T }`, of size `W = min(N, 2T+1)`.

Moreover, if `2T+1 < N`, the arc does not wrap, and the shrinking-window
algorithm starts with the `2T+1` initial values and computes `2(T-s)-1` cells
at step `s=0,...,T-1` (from width `2(T-s)+1` to width `2(T-s)-1`). The total
number of local rule evaluations is

`sum_{s=0}^{T-1} (2(T-s)-1) = T^2`.

If `2T+1 >= N`, then `N <= 2T+1` and materializing the whole ring and
simulating `T` steps costs `N*T` rule evaluations. In both cases the number of
initial point queries is `min(N,2T+1)` (and `1` when `T=0`). For an SLP row of
size `g`, each query costs at most `g` node inspections.

Proof: locality of radius one gives the light cone by induction; the shrinking
window discards boundary cells whose remaining time to influence the target is
negative. Exact counts are asserted in `checks.check_cone_battery` (9072
checks over all 256 binary rules on small instances, selected rules over
`N=1..8` and `T=0..4`, all targets; 0 failures). Independent reference
comparison against `experiments.reference.ca.evolve` gave 180 matches.

Consequences:

1. SLP row + unary `T`: `W <= 2T+1 = O(input size)`, so point queries
   `O(W*g)` plus rule evaluations `O(T^2)` are polynomial. **In P** (any fixed
   rule; rule-in-input q-ary table lookup is O(1) after reading the table).
2. Explicit row + binary `T`: simulate the ring in place using `N` ring bits
   and a binary step counter of `ceil_log2(T+1)` bits. Space
   `O(N + log T)` = polynomial. **In PSPACE**.
3. SLP row + binary `T`: `W <= min(2^(g-1), 2T+1) <= 2^(O(g+|T|))`; each of
   `W` initial queries costs `g`; simulating `W` cells for `T` steps costs
   `O(W*T)` time and `O(W+g+|T|)` space, both exponential in the input size.
   **In EXPTIME**.

### Lemma 2 (purely periodic row collapse)

Let `w` of length `N = p*k` satisfy `w[i] = block[i mod p]`. The map
`phi: Sigma^p -> Sigma^N`, `phi(y)[i] = y[i mod p]`, is translation-invariant
and commutes with every radius-one rule: `F_N(phi(y)) = phi(F_p(y))`. Hence
`x_T[i] = y_T[i mod p]` where `y` is the p-cell ring orbit from `block`.

Therefore a purely periodic row can be simulated on the p-cell ring:
- if `p = O(log input)` and `q` constant, the state space `q^p` is
  polynomial; cycle detection answers arbitrary binary `T` in polynomial time;
- for arbitrary period `p`, space is `O(p + log T)` = PSPACE (and `O(p*T)`
  time), not exponential merely because `N` is large.

Verified in `checks.check_periodic_battery`: 144 exact wide-vs-small evolution
comparisons for rules 30/90/110, block lengths 1..4, repeats 1..3, steps 0..3;
cycle jumps to `T=1,000,000,007` checked against direct orbit computation; a
purely periodic SLP row of length `N=2^20` (22 nodes) is predicted with the
cone algorithm using 9 initial queries and 16 rule evaluations at `T=4`. A
seed+padding row `[1,0,1]||0^13` has minimal period 16 (it is not a
repetition of a shorter block); the test asserts `minimal_period == 16` and
`not is_pure_periodic`.

### Lemma 3 (TM to radius-one q-ary CA, exact local simulation)

Given a deterministic single-tape TM `M` with `A` tape symbols and `Q`
states, define CA alphabet size `q = A + A*Q`:
- plain symbol `s in {0,...,A-1}` encodes a cell without head;
- `(s,q_state)` encodes `A + s*Q + q_state` for a cell carrying the head in
  state `q_state` over tape symbol `s`.

The radius-one local rule `tm_ca_step_symbol(M; l,c,r)` is:
1. If centre is a head `(s,q)`:
   - halting state: keep it (absorbing);
   - transition `(q,s) -> (q',s',0)`: new centre `(s',q')`;
   - transition moving left/right: new centre plain `s'` (head leaves).
2. If centre is plain `s`:
   - if left neighbour is a non-halting head `(s_L,q_L)` whose transition moves
     right (`+1`), new centre `(s, q_L')`;
   - else if right neighbour is a non-halting head whose transition moves left
     (`-1`), new centre `(s, q_R')`;
   - else unchanged plain `s`.

Priority order resolves invalid configurations with multiple heads; every
reachable configuration of a valid TM has exactly one head, and one CA step
equals one TM step on encoded configurations. Proof is by the three cases
(centre head, left head moving in, right head moving in); the old head cell
becomes plain and the destination neighbour becomes the new head in the same
synchronous update.

Verified in `checks.check_tm_ca_battery`: 4 small TMs (toggle-halt,
move-and-write-101, left-flip-halt, scan-toggle forever), tape lengths 3 and
4, all initial tapes, all head positions, steps 0..4: 7040 trace checks, 0
failures; each check compares the full decoded tape, head position and state
against direct TM simulation.

### Lemma 4 (circuit to TM compiler and explicit CVP reduction)

`circuit_to_tm` compiles a topological Boolean circuit (NOT/COPY/AND/OR/NAND/
XOR, unbounded fan-out, single output) into a total deterministic single-tape
TM with tape layout:
- positions `0..n_inputs-1`: primary input bits;
- positions `n_inputs..n_inputs+n_gates-1`: gate values, initialised to 0.

The head starts at the first input position of gate 0. Each gate is compiled
to a straight-line read/move/write sequence; control states store the two read
bits so that the output value is determined before writing the gate's cell.
All path lengths are independent of read values, so the halt time `T` is the
same for all inputs (verified on all small instances). The compiler creates
`O(n_gates * tape_length)` states; the CA rule table has
`q^3 = (2 + 2Q)^3` entries, polynomial in circuit size for the explicit CA
reduction. No optimality is claimed.

Composing Lemmas 3 and 4 gives the explicit reduction
**CVP -> deterministic TM -> q-ary radius-one CA prediction** with unary `T`
and explicit row. Verified in `checks.check_cvp_battery` on 5 circuits
(`not1`, `and2`, `nand2`, `fanout2`, `three2`) for all input assignments:
TM states 6,14,14,31,32; `q_ca` 14,30,30,64,66; rule table entries up to
287,496; halt steps 3,5,5,13,12; 26 instance checks all match direct circuit
evaluation and direct TM output.

### Lemma 5 (Wang tiling correspondence)

For a q-ary radius-one rule `f`, define the tile for triple `(l,c,h)` as

`tile(l,c,h) = (north = f(l,c,h), south = c, east = (c,h), west = (l,c))`.

A height-`T` grid of such tiles on a horizontal cylinder with bottom south
colours `w_0` and matching east/west and north/south colours is in bijection
with the length-`T` CA trajectory from `w_0`; the top row's north colours are
`w_T`. Proof: horizontal matching makes tile `x`'s triple equal to
`(w_t[x-1], w_t[x], w_t[x+1])`; vertical matching identifies the lower tile's
north `f(l,c,h)` with the upper tile's south centre; the tile set contains
exactly the rule graph.

Verified in `checks.check_tiling_battery` for rules 30, 90, 110:
- width 3, height 2 and width 2, height 3, all 8 binary rule tiles; 6 exact
  brute-force enumerations each returned exactly one tiling and the top row
  matched direct CA simulation (32 checks total including validity and
  boundary checks);
- nondeterministic witness: 2 tiles with the same south/east/west colours and
  different north colours have exactly 2 tilings with bottom boundary `[0]`,
  with top colours `0` and `1`. Thus nondeterministic tilings do not define a
  unique predicted output.

`cvp_to_wang_tiling` composes Lemmas 3–5: the 1-gate NAND circuit produces a
5×3 valid Wang grid for each of the 4 input assignments, and the top-row
colour at the output position decodes to the circuit output.

### Lemma 6 (compressed-word sweep reduction)

Let `M` be a DFA with `s` states. Bottom-up transition composition over an SLP
of `g` nodes computes `delta*(start, w)` in `O(g*s)` table lookups
(`slp_eval_dfa`, same baseline as Round-6 finite-state evaluation). The same
word is encoded into a radius-one CA row over alphabet size `q = 2 + 2s`:
- cell 0 initially holds the head symbol `(w[0], start)`;
- cells `1..N-1` hold plain `w[j]`.

The CA rule moves the head one cell right per step, preserving the tape symbol
and updating the state by `delta`. After `T=N` steps the head returns to cell
0 carrying the state after consuming the whole word; decoding cell 0 gives
`delta*(start,w)`. The target SLP is obtained by replacing only the leftmost
terminal of the source SLP with the head symbol; the modified copy has at most
`g + depth <= 2g` nodes and the same expanded length.

Verified in `checks.check_compressed_word_battery`: 2 DFAs (parity, `contains_11`)
× 6 explicit words, plus 6 longer compressed-word grammars, all match direct
DFA runs and bottom-up SLP evaluation; description/seed encodings checked on
two grammars (84 checks, 0 failures).

### Lemma 7 (seed+padding SLP and grammar description encoding)

`slp_seed_padding(seed, pad, width)` builds a hash-consed grammar for
`seed || pad^(width-|seed|)` with `O(|seed| + log width)` nodes:
- a balanced grammar for `seed` (at most `2|seed|-1` nodes);
- a self-concatenation chain for `pad` repeated `width-|seed|` times
  (`O(log width)` nodes);
- one concatenation.

`encode_slp_description` writes a deterministic bit encoding of an SLP's node
list; for a size-`g` binary SLP with `ref = ceil_log2(g)` bits per child
reference, it has length `1 + 3*(#terminals) + (2+2*ref)*(#cats) = O(g log g)`.

Verified in `checks.check_slp_bounds` and `checks.check_succinct_battery`:
widths up to `2^40` by point query without expansion; one 6-bit seed at
`N=2^40` uses 82 nodes; a 47-bit grammar description padded to width `2^30`
uses 82 nodes.

---

## 4. Theorems and reductions

The structured records are in `theorems.py` and `data/results.json`. The
status labels here match the project convention; external dependencies are in
`hypotheses` and are not counted as local verifications.

### Theorem 1 (upper bounds and cone lemma) — proved

See Lemma 1. Statements:
1. SLP row + unary `T` prediction is in P for every fixed rule table.
2. Explicit row + binary `T` prediction is in PSPACE.
3. SLP row + binary `T` prediction is in EXPTIME.

### Theorem 2 (pure periodic collapse) — proved

See Lemma 2. A pure periodic row of period `p` reduces to the p-cell ring; if
`p=O(log input)` prediction is polynomial for arbitrary binary `T`; if `p` is
arbitrary and `T` binary the problem is in PSPACE. Exponential width alone
does not produce EXPTIME hardness.

### Theorem 3 (unary `T` P-completeness) — proved locally; Rule-110 P-hardness cited

- For fixed binary Rule 110, explicit-row prediction with unary `T` is
  P-complete by Neary–Woods (external citation; reported in the Round-5
  source audit, not re-read in primary text here).
- **Wrapper corollary (local):** every explicit row of length `N` is generated
  by an SLP with at most `2N-1` nodes (`from_word`). Hence SLP-row unary-`T`
  prediction for Rule 110 is P-hard; with Lemma 1 it is P-complete. Verified
  mechanically for small rows in `check_rule110_battery` (80 wrapper checks),
  plus Rule 110 nonlinearity witness (second discrete difference in `l,c` at
  `h=1` is 1).
- **CA-B-input** (8-bit rule number) is the union of 256 fixed rules, so it
  has the same classes once any fixed rule is P-hard; rule-in-input adds only
  a constant factor, not circuit-encoding power.
- **CA-q-input** (explicit `q^3` table): by Lemma 1 in P; P-hard by the
  explicit CVP->TM->CA reduction of Lemma 4. The q-ary rule table size is
  polynomial in the circuit size, not bounded by 256.

### Theorem 4 (explicit row + binary `T` PSPACE-complete) — proved for fixed universal q-ary rule

Let `R_U` be the q-ary radius-one rule compiled by Lemma 3 from a fixed
universal Turing machine `U`. Then explicit-row prediction with binary `T` is
PSPACE-complete:
- **Membership:** Lemma 1(2): ring of `N` symbols plus a binary counter of
  `ceil_log2(T+1)` bits; space `O(N + log T)`.
- **Hardness:** for any polynomial-space machine `M` on input `x`, use `U` to
  simulate `M` on a ring whose width is the tape-space bound (polynomial in
  `|x|`; a cyclic tape or boundary markers can be encoded with polynomial
  overhead); make the machine write acceptance at a designated cell (e.g. 0)
  and enter an absorbing halt state; set binary `T` to a known exponential
  time bound `2^{poly(|x|)}` (poly many bits). The initial row is explicit of
  polynomial length; the target cell 0 at time `T` gives acceptance. A fixed
  universal TM and an absorbing-halt convention are standard; the local
  TM->CA simulation is Lemma 3.
- The analogous statement for fixed **binary** Rule 110 is not proved here;
  it is C1 below (conditional on `H110-ring`).

### Theorem 5 (SLP row + binary `T` EXPTIME-complete) — proved for fixed universal q-ary rule

Again let `R_U` be the fixed q-ary rule compiled from a fixed universal TM.
SLP-row prediction with binary `T` is EXPTIME-complete:
- **Membership:** Lemma 1(3): window width `W <= 2^{O(g+|T|)}`, time `W*T`
  and space `O(W+g+|T|)` are exponential in the input size.
- **Hardness:** let `L` be any deterministic exponential-time language with
  decider `M`, running in time and space at most `2^{p(n)}` on input `x` of
  length `n`. The initial tape configuration of `U` simulating `M` on `x` is
  `seed` (encoding machine/input, polynomial length) followed by
  `blank^(N-|seed|)` with `N=2^{O(p(n))}`. By Lemma 7 this row is generated by
  an SLP with `O(n + log N) = poly(n)` nodes. Choose `T=2^{O(p(n))}` written
  in binary (polynomial many bits) with an absorbing halt and answer written
  at a designated cell. Prediction equals acceptance. This does not rely on
  an arbitrary incompressible SLP expansion: a **seed+padding row** suffices.
- **Named source reductions:**
  - **Succinct CVP:** EXPTIME-complete (standard external theorem, Theorem 6);
    its implicit circuit is evaluated by a fixed exponential-time evaluator;
    after composition with `R_U` and the seed+padding wrapper it becomes an
    SLP-row binary-`T` CA instance.
  - **Compressed membership in a fixed deterministic linear language:**
    PSPACE-complete (Lohrey 2006 Cor. 6.7, reported in the Round-5 audit; not
    re-read in primary text here). A polynomial-space decider for an input
    grammar of size `g` uses polynomial space; encode the grammar description
    as a polynomial-size seed and choose exponential binary `T`. This already
    reduces to the explicit-row binary-`T` PSPACE-complete variant of Theorem
    4 (the row has polynomial length), and a fortiori to the SLP-row variant.
    The grammar description encoder and seed+padding SLP are verified locally
    (`checks.check_compressed_word_battery`, `checks.check_succinct_battery`).
- **Why explicit row does not suffice for EXPTIME:** by Theorem 1(2),
  explicit-row binary-`T` prediction is in PSPACE; a reduction from
  EXPTIME-complete succinct CVP to it would imply `EXPTIME = PSPACE` (an open
  collapse). The exponential-width row (seed+padding SLP) is the ingredient
  that crosses the PSPACE/EXPTIME boundary.

### Theorem 6 (succinct circuits) — wrapper proved; source EXPTIME-completeness cited

A succinct circuit is a small descriptor circuit `D` on `m` address bits
generating `S=2^m` gate descriptors (type and input references) of an
implicit circuit. Succinct CVP is EXPTIME-complete (standard external theorem,
cited; not reproved here). The reduction path is:

`D` -> fixed universal exponential-time evaluator (or bounded explicit
expansion for small `D`) -> TM -> fixed q-ary CA `R_U` -> SLP row
`description(D,x)||blank^(N-|...|)` with binary `T`.

The implementation's descriptor gate basis is NOT/COPY/AND/OR/NAND/XOR;
constant gates are inessential and can be added as 0-ary gates or hardwired.

Local verification (`checks.check_succinct_battery`):
- `m=1, S=2, n_inputs=1` descriptor (`COPY`, `NAND`) expands to 2 gates;
  both inputs evaluated by direct recursive evaluator, explicit circuit and
  the full CVP->CA pipeline (q-ary CA); all match;
- `m=2, S=4, n_inputs=2` four-gate descriptor expands and matches the direct
  recursive evaluator on all 4 inputs;
- a grammar description of 47 bits padded to width `2^30` is represented by an
  SLP with 82 nodes and exact point queries; width `1024` and width `63`
  expansions are exact.
The local checks validate the encoding/expansion implementation on small
instances; the general EXPTIME-hardness is the cited succinct-CVP theorem
composed with Theorem 5.

### Theorem 7 (tiling reductions) — proved locally for the correspondence

See Lemma 5. Deterministic (upward-functional) tiling prediction is exactly
radius-one CA prediction on the tile alphabet, so the P/PSPACE/EXPTIME
classification transfers:
- CVP -> TM -> CA -> Wang tiling (verified for the 1-gate NAND on all inputs:
  5×3 valid cylindrical grids, top colour decodes output).
- Rule 30/90/110 unique-solution checks for small grids; nondeterministic
  two-tile witness with two top colours.
- General nondeterministic bounded tiling **existence** is not a deterministic
  prediction problem; it corresponds to nondeterministic CA reachability (or a
  deterministic exponential search), and is not claimed here to reduce to
  deterministic prediction without such a search. NEXP-style succinct tiling
  theorems are not proved here.

### Theorem 8 (compressed word problems) — proved locally for finite-state; PSPACE membership source cited

- **Finite-state/monoid compressed word problem:** bottom-up `O(g*s)`
  evaluation; exact moving-head sweep CA reduction with binary `T=N`,
  target SLP size `<= g+depth <= 2g`; verified on 2 DFAs, explicit and
  compressed words (84 checks). This is a `P` problem and the sweep rule is
  not universal; it is a reduction into a restricted SLP-row binary-`T` CA
  family, not a hardness result.
- **Hard compressed membership:** fixed deterministic linear language with
  PSPACE-complete compressed membership (Lohrey 2006 Cor. 6.7, cited/reported
  in Round-5 audit). Reduces to explicit-row binary-`T` CA via Theorem 4 and
  hence to SLP-row binary-`T` via Theorem 5; the grammar description seed and
  seed+padding wrapper are verified locally. The hardness statement depends on
  the external compressed-membership theorem, which was not re-read in primary
  text in this lane.

### Theorem 9 (rule-axis and row-axis distinctions) — proved

- Binary rule-in-input is only 256 fixed rules; complexity classes are the
  union over fixed rules. It cannot directly encode a circuit; explicit
  reductions here require q-ary rule-in-input or a fixed universal q-ary rule.
- Fixed q-ary universal rule gives the PSPACE/EXPTIME theorems above without
  needing rule-in-input; the rule table is fixed but not written in the
  instance.
- Fixed binary Rule 110: unary-`T` P-completeness is cited; binary-`T`
  PSPACE/EXPTIME statements are conditional on `H110-ring` (C1).
- Row axis: explicit row -> PSPACE (binary `T`); pure periodic row -> PSPACE
  or P (p-ring); arbitrary SLP/seed+padding row -> EXPTIME (binary `T`);
  unary `T` -> P-complete regardless of SLP compression.
- The exact axes table is in `theorems.py` (`AXES_TABLE`) and
  `data/results.json["theorems"]["axes_table"]`.

---

## 5. Explicit reduction instances verified

All counts below are from the committed `data/results.json`; the test file
asserts they reproduce exactly.

| battery | checks | failures | what was checked |
|---|---:|---:|---|
| `slp_bounds` | 324 | 0 | doubling chains `g=1..10` (length `2^(g-1)`, point query depth `g`); seed+padding expansions and point queries up to width `2^40`; periodic SLP |
| `cone` | 9072 | 0 | all 256 binary rules on small instances; 9 selected rules over `N=1..8`, `T=0..4`, all targets; exact query/evaluation formulas; SLP point-query cone; 180 independent reference simulation matches |
| `tm_ca` | 7040 | 0 | 4 small TMs, tape lengths 3–4, all tapes/heads, steps 0–4: full decoded tape, head position and state match direct TM trace |
| `cvp` | 26 | 0 | 5 circuits, all input assignments: direct CVP = compiled TM = compiled q-ary CA; NAND Wang tiling 4 inputs |
| `succinct` | 31 | 0 | `m=1,S=2` and `m=2,S=4` descriptors: direct recursive = explicit expansion; `S=2` through CA pipeline; seed+padding wrapper widths 63/1024/`2^30` |
| `tiling` | 32 | 0 | rules 30/90/110 unique tilings (3×2 and 2×3); nondeterministic 2-tile witness with 2 top colours |
| `compressed_word` | 84 | 0 | 2 DFAs × explicit words; 6 compressed-word grammars; grammar description/seed wrappers |
| `periodic` | 241 | 0 | 144 wide-vs-small evolution comparisons; cycle jumps to `10^9+7`; `N=2^20` periodic SLP cone query; non-periodic seed+padding witness |
| `rule110` | 91 | 0 | Rule-110 nonlinearity witness; 80 SLP-wrapper checks on explicit rows |
| **total** | **16941** | **0** | |

Specific small-instance parameters:

- Circuit instances: `not1` (`n_inputs=1,n_gates=1`, TM states 6, `q_ca=14`,
  table 2,744, `T=3`); `and2` (states 14, `q=30`, table 27,000, `T=5`);
  `nand2` (same sizes); `fanout2` (states 31, `q=64`, table 262,144, `T=13`);
  `three2` (states 32, `q=66`, table 287,496, `T=12`). All input assignments
  matched.
- Succinct descriptor: 47-bit grammar description; width `2^30` target SLP has
  82 nodes.
- Compressed words: parity 2-state and `contains_11` 3-state DFAs; `T=N=8`
  examples with source SLP nodes 4–6 and target SLP nodes 7–9; sweep CA
  alphabet `q=6` for parity.
- Periodic: 144 equality rows; huge periodic cone `N=1,048,576`, `p=2`,
  `T=4`, `slp_nodes=22`, 9 initial queries, 16 rule evaluations.

What the finite checks do **not** establish: Rule-110 universality or its
exact ring/gadget structure, EXPTIME-completeness of succinct CVP, PSPACE-
completeness of compressed linear-language membership, or the universal-TM
construction itself. Those are explicit external hypotheses in the theorem
records.

---

## 6. Hypotheses, conditional statements, and conjectures

### H110-ring (not verified locally; conditional for binary Rule 110)

There is a polynomial-time simulation of:
- a polynomial-space TM on a finite ring of width polynomial in its tape
  space, with binary horizon `T` exponential, using Rule 110; and
- an exponential-space/time TM using a seed in a periodic background whose
  ring width is polynomial in the TM space, with an SLP seed+padding row.

Under `H110-ring`, Theorems 4 and 5 lift from fixed universal q-ary rules to
the fixed binary radius-one Rule 110 model. The unary-`T` P-completeness part
for Rule 110 is the cited Neary–Woods result and does not depend on
`H110-ring`.

### External citations used as hypotheses

- Neary–Woods, "P-completeness of cellular automaton Rule 110": Rule 110
  prediction with explicit initial row and unary `T` is P-complete (reported
  in Round-5 source audit; not re-read locally).
- Succinct CVP is EXPTIME-complete (standard complexity theorem; not reproved
  here).
- Lohrey 2006, SIAM J. Comput. 35(5):1210–1240, Corollary 6.7: compressed
  membership in a fixed deterministic linear language is PSPACE-complete
  (reported in Round-5 audit; not re-read in primary text in this lane).
- Standard existence of a fixed deterministic universal Turing machine.

### Conjectures / open (explicitly not proved here)

- **C1 (binary Rule 110 lifts):** fixed binary radius-one Rule 110
  explicit-row binary-`T` prediction is PSPACE-complete and SLP-row
  binary-`T` prediction is EXPTIME-complete under `H110-ring` (time polynomial
  in the simulated horizon and width polynomial in simulated tape space). The
  structural simulation hypothesis is not replaced here by an explicit
  verified gadget library.
- **C2 (additive/affine rules):** the complexity of SLP-row binary-`T`
  prediction for fixed additive rules (Rule 90/102/150) is not settled here.
  Round-6 dyadic shift-XOR DAGs give polynomial-size representations for dyadic
  blocks but do not immediately decide arbitrary binary-horizon compressed
  prediction; no hardness reduction is claimed.
- **Nondeterministic/succinct tiling and NEXP-style classes:** not addressed
  beyond the deterministic tiling correspondence and the explicit
  nondeterministic witness. Any NEXP-hardness claim would require a separate
  succinct-tiling reduction and is out of this lane's verified scope.

### Strongest objections

1. **Model gap:** explicit reductions are q-ary, not binary radius-one;
   turning q-ary CA into single-cell binary radius-one CA needs a block
   simulation gadget. The binary fixed-rule binary-`T` statements are
   conditional or cited, not locally verified.
2. **External complexity theorems:** Rule-110 P-completeness, succinct-CVP
   EXPTIME-completeness, and compressed-membership PSPACE-completeness are
   cited; finite checks of the wrappers do not prove those source theorems.
3. **Universal simulation overhead:** the EXPTIME hardness of Theorem 5 uses a
   fixed universal TM with an absorbing halt and answer-at-designated-cell
   convention; the time overhead and space bound are polynomial
   re-encodings, but the exact constants/encoding are not optimized or
   formally verified for arbitrary machines.
4. **Small-instance verification only:** the 16,829 checks validate the local
   compiler/reduction code on bounded sizes, not the asymptotic theorems.
5. **Nondeterministic tiling:** the two-tile witness refutes a naive direct
   reduction from tiling existence to deterministic prediction, but says
   nothing about the complexity of the associated deterministic search
   problem.

---

## 7. Next experiments / recommendations

1. **Remove `H110-ring` (highest value):** implement or verify an explicit
   Rule-110 gadget/tableau simulation (or a block encoding of a fixed q-ary
   universal CA into a single-cell binary radius-one CA) and check small
   simulation traces against the q-ary CA and TM reference.
2. **Additive binary-horizon compressed prediction:** determine whether
   Rule 90/102/150 SLP-row binary-`T` prediction admits a polynomial algorithm
   using dyadic shift-XOR DAGs, or find a reduction; keep the exact-vs-
   asymptotic distinction and avoid claiming hardness from the generic cone.
3. **Succinct tiling / NEXP:** formulate explicit succinct Wang tiling
   reductions with binary dimensions and state exact hypotheses if pursued.
4. **Independently verify external citations:** check primary PDFs for
   Neary–Woods theorem numbering/encoding structure, succinct CVP textbook
   statement, and Lohrey Cor. 6.7 language.
5. **Adversarial audit:** try to refute the row-axis classification with
   alternative SLP encodings (e.g., seed representing an arbitrary program vs
   blank workspace) and verify that purely periodic compression really
   collapses to the p-ring on larger exhaustive small sizes.
