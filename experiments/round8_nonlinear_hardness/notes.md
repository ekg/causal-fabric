# Lane B3 — Round 8: nonlinear hardness via block CA, q-ary transfer, and a direct-simulation obstruction

**Status labels:** `proved`, `independently reproduced` (where applicable),
`numerically supported`, `conjectural`, `refuted`.
Everything in this lane is exact finite enumeration or integer/Boolean
arithmetic. No floating point, wall-clock timing, or asymptotic exponent
fitted to small sizes is used. External complexity statements are cited with
explicit hypotheses and are not claimed as local proofs.

## 0. Reproduction and artifacts

```bash
python3 -m experiments.round8_nonlinear_hardness.run_all
python3 -m pytest -q tests/test_round8_nonlinear_hardness.py
```

Artifacts:

- `experiments/round8_nonlinear_hardness/block_ca.py` — `BlockCA(b)` model,
  q-ary ↔ block symbol embedding and rule-table conversion, flattened bit
  encoding, ANF nonlinearity helpers, and the exhaustive no-go checker.
- `experiments/round8_nonlinear_hardness/reductions.py` — explicit reduction
  constructors: CVP → TM → q-ary CA → block CA → block Wang tiling;
  SLP-DFA sweep → q-ary CA → block CA and binary block-SLP recoding;
  size/count separation table; reduction catalogue.
- `experiments/round8_nonlinear_hardness/theorems.py` — machine-readable
  models, hypotheses, theorems, axes table, and open questions.
- `experiments/round8_nonlinear_hardness/checks.py` — bounded exact
  verification batteries.
- `experiments/round8_nonlinear_hardness/run_all.py` — writes
  `data/results.json` and `manifest.json` with SHA-256.
- `experiments/round8_nonlinear_hardness/data/results.json`,
  `manifest.json` — deterministic results and hash.
- `experiments/round8_nonlinear_hardness/claims.tsv` — claim ledger.

The committed results file has **371,009 exact checks with 0 failures**:

| battery | checks | failures | what is checked |
|---|---:|---:|---|
| `model_separation` | 149 | 0 | table-size inequalities, rule counts, direct-simulation rule bound, ANF degrees of elementary rules |
| `block_encoding` | 19,602 | 0 | all 256 q=2 rule tables and trajectories; selected q=3,4,5,8 nonlinear rules on all rows; flattening/regrouping; q=2^b reverse conversion |
| `no_go` | 350,986 | 0 | exhaustive 256 binary rules × 24 injective L=2 encodings for q=3,4; L=3 samples q=5,8; positive q=2,L=1 boundary; nonlinear witnesses; fixed nonlinear rule `(l*c+r) mod q` failed by all 256 binary rules at q=3,4 |
| `reductions` | 202 | 0 | 5 circuits all inputs (22 instances) through block CA; 4 NAND block Wang grids; 2 DFAs × (6 explicit words + 3 compressed grammars); nonlinearity of circuit/DFA block rules |
| `block_seed_padding` | 50 | 0 | q=14,b=4 seed `[1,2,3]` padded to `2^30` blocks = `2^32` bits; 64 block-SLP nodes / 70 binary-SLP nodes; exact point queries |
| `rule30_facts` | 20 | 0 | exact truth-table identity, left/not-right permutivity, finite rings N=1..6 |

The run takes about 4.3 s on the development machine. The tests assert the
key counts, the manifest hash, and the mathematical invariants. Bounded
finite checks validate the implemented constructions, not the asymptotic
theorems and not external source results.

## 1. Objective and models

The Round-8 frontier asks for a comparable hardness/reduction for nonlinear CA
prediction other than or unblocking Rule 110. This lane attacks the
**rule/alphabet/model boundary** directly:

1. **Block CA hardness transfer.** Turn q-ary radius-one CA prediction
   (including a fixed q-ary universal rule) into a **fixed binary block CA**
   prediction problem with a fixed block width `b`, and verify explicit
   CVP/tiling/compressed-word instances through the transfer.
2. **Direct-simulation obstruction and model separation.** Prove that a q-ary
   CA with `q >= 3` cannot be simulated blockwise in one synchronous step by
   a **single-cell binary radius-one** CA under any symbolwise injective
   encoding, and quantify how few q-ary rules are directly simulable. This is
   the precise obstruction explaining why the block/q-ary hardness does not
   automatically become fixed binary radius-one hardness (Rule-110/H1-style
   simulation gadget territory).
3. **Rule 30.** Record exact local structural facts and explicitly leave
   Rule-30 hardness open; no hardness claim is made from failed search.

### 1.1 Declared models

- **CA-q**: `q`-ary radius-one ring CA. Alphabet
  `Sigma_q = {0,...,q-1}`, local rule `f: Sigma_q^3 -> Sigma_q`,
  synchronous update
  `x_{t+1}[i] = f(x_t[i-1 mod N], x_t[i], x_t[i+1 mod N])`.
- **BlockCA(b)**: radius-one CA whose symbols are `b`-bit binary blocks
  `{0,1}^b`; local rule `F: ({0,1}^b)^3 -> {0,1}^b` reads `3b` bits and
  writes `b` bits. Equivalently it is `CA-q` with `q = 2^b` and symbols
  recoded as `b`-bit blocks. It is **not** a single-cell binary radius-one CA
  when `b >= 2`.
- **CA-B-fixed**: single-cell binary radius-one ring CA with fixed rule
  `R in {0,...,255}` and convention
  `f_R(l,c,h) = (R >> (4l+2c+h)) & 1`; exactly 256 possible rules.
- **CA-B-input**: binary radius-one with the 8-bit rule number part of the
  input; a finite union of the 256 fixed-rule problems, not an
  instance-scalable table.
- **Rule-table-input**: the local rule table is part of the instance:
  `q^3` entries for CA-q, or `2^(3b)` entries of `b` bits for BlockCA(b).
- **Symbolwise block code**: injective `phi: Sigma_q -> {0,1}^L`; encoding
  replaces each symbol independently by its `L`-bit code (no cross-cell
  redundancy).
- **Direct one-step simulation**: one synchronous binary radius-one step on
  the flattened `LN`-bit row, followed by regrouping every `L` bits, equals
  `phi^N(f(x))` for all q-ary configurations; no auxiliary cells, no time
  dilation.

Rows and horizons follow the Round-7B conventions: explicit row, SLP row
(`N <= 2^(g-1)`, point query visits `<= g` nodes), seed+padding row of SLP
size `O(|seed| + log N)`, unary/binary `T`. Ring boundary unless stated.

## 2. Theorem 1 — exact q-ary ↔ block encoding

**Theorem 1 (proved).** Let `q >= 2`, `b = ceil_log2(q)`, and let
`psi: Sigma_q -> {0,1}^b` be an injective symbol code (we use the identity
embedding `s -> b`-bit representation of `s`). For any q-ary radius-one rule
`f`, define the total block rule

```
F(psi(l), psi(c), psi(r)) = psi(f(l,c,r))    on valid triples
F(l,c,r) = 0                                 if any block is an unused code.
```

Then for every ring width `N` and every q-ary initial row `x`:

```
BlockCA(b) trajectory from psi^N(x)  ==  psi^N(x_t)  for all t >= 0.
```

**Proof.** Induction on `t`. At `t=0` it is the encoding definition. At step
`t+1`, block `i` holds `psi(x_t[i])`, and the block rule reads the three
blocks `i-1,i,i+1`, i.e. valid codes `psi(x_t[i-1])`, `psi(x_t[i])`,
`psi(x_t[i+1])`, and returns `psi(f(x_t[i-1], x_t[i], x_t[i+1]))`. Valid rows
stay valid because the rule outputs a q-ary symbol. ∎

**Table-size bound (proved).** For `b = ceil_log2(q)` we have
`2^(b-1) < q <= 2^b`, so `2^b < 2q`. The block rule table has
`2^(3b) < 8 q^3` entries, each `b` bits, hence bit size
`b * 2^(3b) < 8 b q^3 = 8 q^3 ceil_log2(q)` bits. Conversely
`q^3 <= 2^(3b)`. Thus for `q = 2^b` (or within a factor 2) the q-ary table
and block table are polynomially equivalent in size; for fixed `q`, `b` is a
fixed constant.

**Smallest cases.** `q=2, b=1`: BlockCA(1) is exactly binary radius-one CA
and the 256 q-ary tables are the 256 elementary rules. `q=4, b=2`:
BlockCA(2) reads 3 blocks (6 bits) per update.

**Verification (`block_encoding`, 19,602 checks, 0 failures).**
- all 256 q=2 rule tables checked on all 8 triples (2,048 checks);
- trajectory equality for all 256 q=2 rules on all rings `N=1..3`, steps
  `0..2` (10,752 comparisons);
- selected nonlinear rules `(l+2c+3r) mod q`, `(lc+r^2+c+1) mod q`, and
  bitwise Rule 30 when `q` is a power of two, on all rows for q=3 (`N=1..3`,
  312), q=4 (`N=1..3`, 1,008), q=5 (`N=1..2`, 240), q=8 (`N=1..2`, 864);
- selected table conversions on all block triples (128 + 192 + 1,024 + 1,536
  checks);
- flattening/regrouping inverse and exact q=2^b reverse conversion
  (201 + 1,297 checks).

## 3. Theorem 2 — no direct symbolwise block simulation for q ≥ 3

**Setup.** Let `q >= 3`, `L >= 1`, `phi: Sigma_q -> {0,1}^L` injective, and
`g: {0,1}^3 -> {0,1}` a binary radius-one rule. Flatten each symbol to its
`L`-bit code little-endian: block `i` occupies bit positions
`iL, ..., iL+L-1`; bit `j` of a block code is `(code >> j) & 1`. In particular
the **last** bit of a block is bit `L-1` and the **first** bit is bit `0`.

**Theorem 2 (proved obstruction).** After one synchronous binary radius-one
step on the flattened bit row, the output block at block position `i` depends
on the left neighbour `x_{i-1}` only through the last bit of `phi(x_{i-1})`
and on the right neighbour `x_{i+1}` only through the first bit of
`phi(x_{i+1})`; every other output bit is a function of `phi(x_i)` alone.
Consequently:

1. For every injective `phi` with `q >= 3` there are two distinct symbols
   `l1 != l2` whose codes share the last bit; hence for every binary rule `g`
   and every center `c`, right `r`, the binary output block at the center is
   identical for left neighbour `l1` and `l2`.
2. Choosing the q-ary rule `f(l,c,r) = 1` if `l = l1` and `0` otherwise (or
   any rule separating `l1,l2`) makes the q-ary output differ between the two
   configurations while the binary output block does not. Hence no injective
   `phi` and binary radius-one `g` can commute blockwise in one step with
   every q-ary rule.
3. The same argument with first-bit collisions applies to the right
   neighbour.
4. **Quantitative corollary.** For any fixed `phi,g`, the induced q-ary rule
   factors through at most `2 * q * 2 = 4q` signatures
   `(last bit of left code, center symbol, first bit of right code)`, so at
   most `q^(4q)` of the `q^(q^3)` q-ary rules can be directly simulated. For
   `q=3`: at most `3^12 = 531441` of `3^27 = 7625597484987`; for `q=4`: at
   most `4^16 = 4294967296` of `4^64 = 2^128`. The exponent gap is
   `q^3 - 4q > 0` for every `q >= 3` (`3:15`, `4:48`, `5:105`, `8:480`).
5. For `q=2, L=1` the identity code has no last-bit collision and every
   binary radius-one rule `g` is its own q-ary rule; this boundary is exact.

**Proof of the dependency claim.** Write the center code as
`c_0,...,c_{L-1}`. For `L >= 2`, the `L` output bits of the center block are:

- bit `0`: `g(last(phi(l)), c_0, c_1)`;
- bits `j = 1,...,L-2`: `g(c_{j-1}, c_j, c_{j+1})` (if any);
- bit `L-1`: `g(c_{L-2}, c_{L-1}, first(phi(r)))`.

For `L=1`, if an injective code existed, the single output bit would be
`g(phi(l), phi(c), phi(r)) = g(last(phi(l)), c, first(phi(r)))` with
last=first=the bit; for `q>=3` no injective `phi: Sigma_q -> {0,1}` exists at
all, so the obstruction is immediate in that case. In all cases the left
symbol enters only via its last code bit and the right symbol only via its
first code bit. A map into `{0,1}` from `q >= 3` symbols has a collision by
pigeonhole. The witness argument and the `q^(4q)` count follow. ∎

The witness rule `f(l,c,r)=1 iff l=l1` is nonlinear as a Boolean function of
the encoded bits for `b >= 2` (an indicator of a 2-bit block symbol has ANF
degree 2 in the identity `q=4` case); the checks record canonical witness
ANF degrees: `q=3` extended block rule degree 6, `q=4` degree 2, both
nonlinear.

**What this does not rule out.** Auxiliary-cell encodings, multi-step
schedules/time dilation, non-symbolwise global redundant encodings, or
non-blockwise simulation are outside Theorem 2's hypotheses. Constructing
such a gadget from a fixed `BlockCA(b)` (`b >= 2`) or fixed q-ary universal
rule to a fixed single-cell binary radius-one CA is exactly the open
H1/Rule-110-style direction; this lane does not claim it and does not claim
it is impossible.

**Verification (`no_go`, 350,986 checks, 0 failures).**
- exhaustive: for `q=3` and `q=4`, all `24` injective encodings into `L=2`
  bits × all `256` binary rules = `12,288` pairs; every pair has equal binary
  output blocks for a last-bit-colliding left pair, distinct expected q-ary
  blocks, and a commutation failure (3 witness checks plus `2*q^2` left/right
  invariance checks per pair; `129,024` checks for q=3 and `215,040` for q=4,
  including `110,592` and `196,608` invariance checks);
- `L=3` samples: q=5 with 3 encodings × 256 rules (768 pairs, 2,304 checks),
  q=8 with 2 encodings × 256 rules (512 pairs, 1,536 checks);
- positive boundary q=2, L=1: all 256 rules × 8 triples (2,048 checks);
- canonical nonlinear witnesses q=3,q=4 (`6` checks);
- fixed nonlinear rule witness: `f(l,c,r)=(l*c+r) mod q` with identity code
  cannot be directly simulated by any of the 256 binary rules for q=3 or q=4
  (512 failures per q; ANF degrees 6 and 3, both nonlinear).

## 4. Theorem 3 — rule-model separation (fixed binary vs q-ary/block rule-in-input)

**Proved counts and table inequalities.**

| model | local rule count | rule-table input size |
|---|---:|---:|
| single-cell binary radius-one | `256 = 2^8` | 8-bit rule number (constant) |
| CA-q | `q^(q^3)` | `q^3` entries of `ceil_log2(q)` bits |
| BlockCA(b) | `(2^b)^((2^b)^3)` | `2^(3b)` entries of `b` bits |

Exact values: `q=3` gives `3^27 = 7,625,597,484,987` q-ary rules;
`q=4` gives `4^64 = 2^128 = 340,282,366,920,938,463,463,374,607,431,768,211,456`;
`BlockCA(2)` has `2^128` rules; `BlockCA(3)` has `2^1536` rules. BlockCA(1)
has `256` rules and is exactly the single-cell binary radius-one model. The
table-bit inequalities were checked for `q = 2,3,4,5,6,7,8,14,30,64,66`:
always `block_table_bits <= 8*b*q^3` and `qary_table_bits <= block_table_bits`.

**Model separation (proved).**
- Single-cell binary radius-one rule-in-input has only 256 tables: its
  prediction problem is the finite union over the 256 fixed-rule problems.
  The 8-bit rule field cannot encode an unbounded circuit or growing rule
  table.
- CA-q/BlockCA(b) rule-in-input has a rule table of size polynomial in the
  instance (or fixed for a fixed universal rule) and can encode
  instance-dependent local structure; the explicit CVP→TM→CA chain verified
  here uses q-ary tables with `q` growing with the circuit (`q=14,...,66` on
  small circuits) and its block image has block width `b=4,...,7`.
- Combined with Theorem 2, the q-ary/block hardness cannot be transferred to
  single-cell binary radius-one by a zero-overhead symbolwise block encoding.
- **Not proved:** an unconditional complexity-class separation between fixed
  single-cell binary radius-one prediction and fixed q-ary/block-rule
  prediction. Both models are in PSPACE (explicit row, binary `T`) and
  EXPTIME (SLP row, binary `T`) by the Round-7B causal-cone bound (which
  applies verbatim to `q = 2^b` constant). For binary `T`, fixed binary
  radius-one hardness would require one of the 256 fixed rules to be
  universal; that is the open/conjectural Rule-110/H1 question. The result
  here is a formal **model/encoding/rule-count and direct-simulation**
  separation, not a P/PSPACE/EXPTIME separation.
- Exact ANF degrees recorded: Rule 0 degree 0, Rule 30 degree 2 (nonlinear),
  Rule 90 degree 1 (affine), Rule 110 degree 3, Rule 150 degree 1, Rule 255
  degree 0.

## 5. Theorem 4 — block-CA hardness transfer (fixed binary block CA, unconditional modulo H-UTM)

**Hypothesis H-UTM (standard external fact).** A fixed deterministic
single-tape universal Turing machine `U` exists that on input `<M,x>`
simulates `M` on `x` and can write its answer to a designated cell before an
absorbing halt. Unlike H110-ring, this is not a structural CA gadget
hypothesis; it is the standard existence of a universal machine, and the
local TM→q-ary CA compiler is the verified Round-7B compiler
(`tm_ca_step_symbol`, 7,040 trace checks in Round-7B, re-used here). The
simulated tape is cyclic (`ca_core.TM` convention); a space-bounded machine is
encoded on a ring of its space bound with boundary markers or cyclic tape
overhead, as in Round-7B Theorems 4-5; that encoding overhead is a stated
polynomial re-encoding, not separately verified here.

**Theorem 4 (proved under H-UTM).** Let `R_U` be the fixed q-ary radius-one
rule compiled from a fixed universal TM `U` (`q = A + A*Q`), `b =
ceil_log2(q)`, and let `F_U` be the block rule from Theorem 1. Then the
**fixed binary block CA** `BlockCA(b)` with fixed block rule `F_U` (fixed `b`,
fixed `2^(3b)`-entry block table, no rule-in-input, no Rule-110 simulation)
satisfies:

1. **Unary `T`, explicit or SLP row:** in P by the causal-cone bound (window
   at most `min(N, 2T+1)` blocks, each symbol a `b`-bit block; only O(T)
   blocks queried); P-hard because `U` simulates a polynomial-time decider for
   CVP or any P language with polynomial unary horizon.
2. **Binary `T`, explicit row:** in PSPACE (ring of `N` blocks plus binary
   counter of `ceil_log2(T+1)` bits); PSPACE-hard because `U` simulates a
   polynomial-space machine for an exponential binary horizon, with the
   answer written at a designated cell before absorbing halt.
3. **Binary `T`, SLP row:** in EXPTIME (causal cone of `2^(O(g+|T|))` blocks,
   time `O(W*T)` with `T` exponential); EXPTIME-hard because an
   exponential-time machine's initial tape is encoded as a finite seed plus
   blank padding of exponential width, represented by an SLP of
   `O(seed + log N)` nodes (Round-7B Lemma 7); `U` runs for `T=2^{p(n)}` steps
   and the prediction bit is the answer.

The same transfer gives a fixed deterministic **Wang tiling system over
`b`-bit block colours** with the same P/PSPACE/EXPTIME statements (Theorem
5(a)). The local rules of the concrete compiled test instances are nonlinear:
ANF degrees 10 (`not1`, q=14,b=4), 13 (`and2`/`nand2`, q=30,b=5), 7 (parity
DFA, q=6,b=3), 6 (`contains_11` DFA, q=8,b=3), and exhaustive q=4/q=8
bitwise Rule-30 lifts are nonlinear.

**Explicit small-instance verification (`reductions`, 202 checks, 0 failures).**
- Five circuits `not1`, `and2`, `nand2`, `fanout2`, `three2` for all input
  assignments (22 instances): CVP output = q-ary CA trajectory output =
  block CA trajectory output; q-ary and block rows identical; materialized
  block tables match the symbolic rule for `b <= 5`; block widths 4,5,5,6,7
  and q-ary alphabets 14,30,30,64,66.
- Block Wang tilings for the 4 NAND inputs: height 5, width 3, all valid,
  bottom/top rows match the block trajectory, top colour at the output cell
  decodes the circuit result (e.g., inputs `(1,1)` output 0; other inputs
  output 1).
- Same transfer for compressed words (`SLP-DFA-membership`): 2 DFAs × 6
  explicit words + 3 compressed grammars (18 instances), exact state and
  acceptance, q-ary/block trajectory equality, and exact binary-block SLP
  recoding (`b*N` bits).

## 6. Theorem 5 — tiling and compressed-word transfer; seed+padding block SLP

**Theorem 5 (proved locally for the finite constructions; hard
compressed-language statement cited).**

(a) For any block rule `F` on alphabet `{0,1}^b`, the Wang tile set

```
tile(l,c,h) = (north=F(l,c,h), south=c, east=(c,h), west=(l,c))
```

gives an exact bijection between height-`T` cylindrical tilings with fixed
south boundary and BlockCA(b) trajectories; the top north colours are the
output row. Proof is identical to the Round-7B Lemma 5 with `Sigma={0,1}^b`.
Hence the fixed universal block rule of Theorem 4 yields a **fixed
deterministic Wang tiling system over b-bit block colours** whose prediction
problem has the same P/PSPACE/EXPTIME completeness under H-UTM. General
nondeterministic tiling existence is not deterministic prediction (Round-7B
two-tile witness remains).

(b) The SLP-DFA sweep reduction carries exactly through q-ary CA to
BlockCA(b): with `T=N`, alphabet `q=2+2s`, block width `b=ceil_log2(q)`, the
moving head consumes one block per step and returns to block 0 with the final
DFA state. `recode_block_slp_to_bits` turns a block-symbol SLP into a literal
binary SLP with exactly `b*N` bits (bounded expansion, exact point queries).
The formal word problem is in P (bottom-up `O(g*s)` baseline) — this is an
exact reduction and compression check, not a hardness claim.

(c) For the hard compressed-membership statement (`H-CM-PSPACE`, Lohrey 2006
Cor. 6.7, reported in the Round-5 audit and not re-read here), the grammar
description seed plus blank padding of polynomial/exponential width and the
fixed universal block rule carry the same PSPACE/EXPTIME reductions as
Round-7B Theorems 4–5. Only the local encoding/wrapper is verified here.

**Seed+padding block SLP check (`block_seed_padding`, 50 checks, 0 failures).**
For `q=14` (`b=4`, from the `not1` compiled circuit), seed `[1,2,3]`, pad 0,
width `2^30` blocks = `2^32` bits:
- block-symbol SLP: `64` nodes;
- binary-block SLP after recoding: `70` nodes;
- exact point queries at blocks `0..5`, `2^29`, `2^30-2`, `2^30-1` return the
  expected block symbol and exact little-endian bits (max query visits 34).

## 7. Rule 30 — bounded facts and explicit open status

Exact checked facts (20 checks): Rule 30 satisfies
`f(l,c,r) = l XOR (c OR r)` on all 8 triples; its ANF degree is 2 (nonlinear);
it is left-permutive (for every `c,r`, `l -> f` is a bijection) and not
right-permutive (`c=1` makes it independent of `r`). Finite-ring image counts
for `N=1..6` are recorded (`1,3,5,11,26,52` distinct images out of
`2,4,8,16,32,64` states; non-injective and non-surjective on all six rings).

**No Rule-30 hardness reduction and no Rule-30 impossibility theorem is
proved or claimed here.** Absence of a reduction is not evidence of hardness;
Rule-30 binary-`T` prediction remains open. Finite-ring image counts do not
extrapolate to infinite-line or asymptotic claims.

## 8. What the finite checks do not establish

- H-UTM (standard universal-TM existence) is cited, not materialized as a
  concrete minimal UTM transition table in this lane; the fixed q-ary
  universal rule `R_U` is therefore abstract up to standard existence.
- The no-go theorem applies only under H-symbolwise-block-code (injective
  symbolwise code, one synchronous binary step, no auxiliary cells/time
  dilation); it does not refute polynomial-overhead block simulations.
- The compressed-membership PSPACE-hardness (`H-CM-PSPACE`) and the standard
  CVP/succinct-CVP statements are external citations; only local reductions,
  wrappers, and finite instances are checked.
- Rule-30 hardness/easiness is not settled.
- No unconditional complexity-class separation between fixed binary
  radius-one and q-ary/block rule-in-input is claimed.
- Bounded checks validate implementations on small instances, not asymptotic
  theorem statements.

## 9. Hypotheses, strongest objections, open risks

**Hypotheses.**
- `H-UTM`: standard fixed deterministic universal TM exists (used by
  B3-T4/T5).
- `H-symbolwise-block-code`: model restriction for B3-T2.
- `H-CM-PSPACE`: cited Lohrey Cor. 6.7 for the hard compressed-language
  corollary.

**Strongest objections.**
1. A fixed binary block CA of width `b>=2` is still not a single-cell binary
   radius-one CA; B3-T2 proves the direct step is impossible, but a
   polynomial-overhead block-simulation gadget could still transfer hardness
   to fixed binary radius-one (potentially unblocking Rule 110).
2. The block hardness theorems for fixed `R_U` inherit H-UTM; no concrete
   universal TM transition table or universal rule table is materialized.
3. Rule-count and table-size separation is an input-encoding/model statement,
   not a complexity-class separation; both fixed models have the same
   PSPACE/EXPTIME upper bounds.
4. The no-go exhaustive checks cover q=3,4 exhaustively and L=3 samples for
   q=5,8; the general proof covers arbitrary q,L but the finite checks are
   bounded.

**Open risks / questions.**
- Rule-30 hardness remains unclassified; our L=3 sample no-go checks do not
  say anything about Rule 30 universality or non-universality.
- The fixed binary radius-one hardness question is unchanged: it would
  require either a concrete universal binary radius-one rule (Rule 110 or
  another of the 256) or a verified simulation gadget from a fixed block/q-ary
  universal rule.
- A concrete small UTM table (to remove H-UTM) and an explicit
  block-simulation gadget are the two largest pieces of engineering left.

## 10. Recommended next steps

1. **B1/B2 interface:** attempt a polynomial-overhead block-simulation gadget
   from a fixed `BlockCA(b)` rule to a single-cell binary radius-one CA.
   Theorem 2 sharply characterizes what a one-step symbolwise gadget cannot
   do; any successful gadget must use auxiliary cells and/or time dilation.
2. **Concrete UTM or universal rule:** materialize a small universal TM
   transition table and compile it via `tm_ca_step_symbol` to remove H-UTM;
   then check the resulting fixed block rule on encoded sample machines.
3. **Rule 30:** do not infer hardness from failed search. If pursued, state
   a concrete reduction or explicit obstruction with hypotheses; otherwise
   leave open as recorded in `theorems.py` B3-O1.
4. **Adversarial replication:** independently test the no-go witness on
   arbitrary `q,L` and try to break the `q^(4q)` bound with non-blockwise or
   multi-step encodings (should not apply under B3-T2's hypotheses, but any
   misinterpretation should be flagged).
