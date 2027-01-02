# R3 — Repaired Blinded Generativity Classification (Wave 4): Pre-Registration

*Written 2027-01-01 before any held-out evaluation run. Frozen: record schema, families, seeds,
features, axes, thresholds, baselines and misses policy. SHA-256 of this file is recorded in
`results.json`. No post-hoc threshold changes; every missed band is reported.*

*Pre-reveal note: after DEV-seed (520xxx) engineering checks only — held-out seeds 510xxx were
never generated or inspected — the certificate was restricted to the three blind structural axes
(1,2,4) and the observer-relative G2 axis (5) is reported separately; the learnability threshold
was set to 0.20 nats on the common suffix window, and axis-2 operands were restricted to the
recent-type set to remove a byte-saturation artifact. All held-out bands below are frozen.*

## 1. Repairs relative to Wave-3 R1

Wave-3 R1 left four residual defects: (i) record-level cardinality/compression metadata leaked class
(metadata classifier BA 0.9938); (ii) the observer-relative G2 test used a 52-state saturating
predictor and an unsatisfiable nested-triple learnability quantifier (refutation degenerate); (iii)
the certificate was a scalar-threshold tuple whose scalar `S8` survived controls; (iv) repair and
redundancy were not separated from constructional accumulation.

R3 repairs these by: (a) every public record is **only** a fixed-length binary token transcript
(`{"format":"blind_binary_transcript_v1","tokens":[256 bits]}`) — no counts, no module graph, no
rule/seed/family field, identical JSON shape and length for every example; (b) a **non-saturating**
online variable-order context predictor (unbounded context table, max order 32 bits, no state cap)
with a frozen-cutoff learnability test and a cumulative-horizon novelty test; (c) a **multi-axis
vector certificate** (axes are not summed; the conjunction is the certificate) with every single
axis scored as a scalar candidate; (d) explicit `NEG-REPAIR` and gadget-inflation controls.

## 2. Held-out data (new seeds and new families, disjoint from all Wave-2/Wave-3 runs)

Master seeds `510001..510020` per family (20 held-out seeds; wave3 used 40-seed ranges in
10000-40000, wave4 R4 uses 98xxx). 8 families x 20 = 160 records; plus 240 gadget-inflated records
and 40 sterile-gadget records. All records 256 tokens = 32 eight-bit blocks, MSB-first.

Positives (new family set; accumulation of constructed block types, each new type computed from
earlier types):
- `POS-ACCUM-XOR`: new type = bitwise XOR of two earlier pool types.
- `POS-ACCUM-ROT`: new type = bitwise rotation of one earlier pool type.
- `POS-ACCUM-CMP`: new type = complement-XOR of two earlier pool types.

Block schedule for positives (32 blocks): 4 seed types (blocks 0-3); then blocks 4-7, 8-11,
12-15, 16-19 each emit one newly constructed first-occurrence type plus three old pool types;
blocks 20-23 emit four old types; blocks 24-27 emit one newly constructed type plus three old
types; blocks 28-31 emit four old types. Old-type choices are seed-determined; new types are
guaranteed not previously present by deterministic retry.

Sterile controls (all 32 blocks):
- `NEG-2CYC`: two distinct blocks alternating (period 2 blocks).
- `NEG-DUP`: duplicated pairs `[A,A,B,B]` repeated (pure copying, period 4).
- `NEG-NOISE`: 256 iid fair bits.
- `NEG-FSM`: deterministic finite-state machine over 4 states/4 output blocks (bounded repertoire).
- `NEG-TOWER`: preprogrammed fixed complete binary XOR tree of depth 3 (8 random leaves, 7 internal
  XOR nodes, postorder = 15 distinct blocks), emitted twice and wrapped (blocks 15-29, 30-31);
  fixed finite hierarchical programme, no new types after block 14.
- `NEG-REPAIR`: fixed 4-block cycle with a single-bit corruption every 9th block followed by a copy
  of the uncorrupted block (repair/redundancy), bounded repertoire, no new construction.

Gadget inflation: for each positive seed and `k in {0,1,2,4}`, take the positive transcript
truncated to `256-8k` tokens and append `k` copies of an 8-bit sterile gadget (alternating
`01010101`, and separately a seed-drawn noise gadget). Sterile-gadget-only records are 32 copies of
each gadget. Held-out family labels are never shown to the observer.

## 3. Public/private separation and blinding checks

- Public record: exactly two keys, `format` and `tokens`; tokens are 256 integers in `{0,1}`.
- The observer module receives only the list of public records; it never imports the generator.
- Frozen checks recorded in `results.json`: (1) zero forbidden keys/values/tokens in every public
  record; (2) identical schema and serialized length for all records; (3) metadata-only classifier
  using record-wrapper features (key set, length, format id) must have BA `<= 0.60` (chance 0.50);
  (4) full-token-shuffle control: shuffle tokens within each public record, re-run observer; at most
  10% of positive records may remain certificate-accepted.

## 4. Observer features (computed from tokens only)

Blocks are consecutive 8-bit words. All features use only the token list.

- **Axis 1 — late new-type rate:** fraction of blocks 24-31 that are first occurrences.
  Numeric `a1_new_late`.
- **Axis 2 — compositional incorporation:** let earlier types be the distinct blocks in order of
  first occurrence. For each block first occurring after block index 3, mark it explained iff it
  equals one of: `a^b`, `a|b`, `a&b`, `interleave(a,b)`, `(~a)^b`, `(a^b)^0xFF` where `a` is the
  most recently first-occurring earlier type and `b` is one of up to the three earlier types
  immediately preceding `a`, or `~a`, `rotl(a,r)`, `rotr(a,r)` for `r in 1..7` (bitwise ops on
  8 bits; interleave alternates bits of `a` and `b`, `a` at even positions). `a2_incorporation` = explained
  fraction (0.0 if no new blocks after block 3). Restricting operands to this small recent set
  avoids the saturation under which a large earlier pool explains almost any 8-bit byte.
- **Axis 3 — persistence/recurrence (diagnostic, not in certificate):** fraction of distinct blocks
  occurring at least twice. `a3_persistence`.
- **Axis 4 — non-periodicity:** minimal block period `q in 1..16` such that blocks 8-31 are periodic
  with period `q` on the window [8,32) (all `i in [8+q,32)` satisfy `blocks[i]==blocks[i-q]`).
  `a4_nonperiodic = 1` if none, else 0. `a4_block_period` reported (`0` if none).
- **Axis 5 — observer-relative G2:** non-saturating predictor = variable-order PPM-style context
  model: contexts are bit suffixes of length 1..32, table `dict[tuple->[c0,c1]]` with no cap,
  KT smoothing `alpha=0.02`, longest seen context used, uniform 0.5 if none. For training cutoff
  `t`, the predictor is built by updating on `tokens[0:t]`, then frozen and scored prequentially
  on `tokens[t:256]` (no future leakage, no updates after cutoff).
  - `novelty`: with `t=64`, cumulative log-loss on `[64,256]` exceeds cumulative loss on
    `[64,128]` by `> 0.5` nats (`a5_novelty_delta`).
  - `learnability`: the frozen `t=32` and `t=160` predictors are both scored on the **common**
    future window `[160,256)`; learnability passes iff
    `mean_loss_t32([160,256)) - mean_loss_t160([160,256)) > 0.20` nats (`a5_learn_delta`).
    This replaces the Wave-3 nested-triple quantifier and compares the two training histories on
    the same targets.
  - `a5_G2 = 1` iff novelty and learnability both pass.
  - Non-saturation check: predictor state count at 256 tokens exceeds state count at 128 tokens.
- **Ideal observer (observer class O_ideal):** knows the generating family; loss `0` on every
  deterministic family and `ln 2` on `NEG-NOISE`. Same novelty/learnability/G2 formulas.

## 5. Frozen multi-axis certificate and pre-registered bands

Certificate `C` (conjunction of three blind structural axes, not a sum):
`a1_new_late >= 0.0625  AND  a2_incorporation >= 0.25  AND  a4_nonperiodic == 1`.
Axis 5 (observer-relative G2) is scored and reported separately in B3 and the scalar table; it is
not folded into `C` because the G2 verdict is observer-class-relative.

- **B1 positives:** each positive subfamily accepted `>= 18/20`; aggregate positives `>= 57/60`.
- **B2 sterile controls:** each sterile family accepted `<= 1/20`; aggregate `<= 2/120`.
- **B3 observer-relative G2:** O_ideal G2 pass `<= 1/20` for every deterministic family and for
  `NEG-NOISE`; O_learn G2 pass `>= 18/20` for each positive subfamily and `>= 15/20` for
  `NEG-TOWER`; O_learn G2 fail `<= 2/20` for `NEG-NOISE`; observer disagreement (ideal fail,
  learner pass) `>= 18/20` on positives and `>= 15/20` on `NEG-TOWER`. Predictor state count is
  strictly larger at 256 than at 128 tokens in `>= 19/20` records of each positive family (growing
  contexts where novel structure occurs), and never shrinks for any main record (no fixed cap).
- **B4 non-scalar insufficiency:** every single-axis thresholded classifier (axis 1, 2, 4, 5 alone
  and the equal-weight sum of axes 1,2,4 with diagnostic threshold 1.5) is reported.
  Pre-registered expectation: no single axis reaches balanced accuracy `>= 0.95` **and** zero
  sterile false accepts; in particular `a5_G2` alone is expected to accept `NEG-TOWER` and the
  sum is expected to accept `NEG-NOISE`. (If an axis does separate all families, report it as a
  miss that narrows the non-scalar claim.)
- **B5 blinding:** zero forbidden metadata; schema variance zero; metadata-only classifier BA
  `<= 0.60`; shuffled-token positive certificate acceptance `<= 10%`.
- **B6 baselines:** certificate balanced accuracy `>= 0.95` (Wilson 95% lower bound `>= 0.85`);
  label-permutation one-sided `p < 0.001` (B=1000); fair-coin 256-bit records false accept `<= 0.05`
  (200 draws; Wilson upper bound reported); majority-class BA = 0.50.
- **B7 gadget inflation:** sterile-gadget-only acceptance `<= 2/40`; for each `k in {1,2,4}` and
  each positive subfamily, certificate acceptance `>= 18/20`; no sterile control becomes accepted
  under gadget inflation (`<= 1/20` per family/k); mean increase of any axis value under gadget
  inflation `<= 0.05` (individual records reported).
- **B8 misses:** every band below threshold is listed with observed value and cause; exploratory
  post-hoc diagnostics are labelled separately.

## 6. Interpretation limits

Finite 256-token transients cannot establish unbounded generativity (G1); passing is a
finite-horizon discrimination statement. The observer is a declared, finite-budget but
non-saturating model class; no claim is made that any observer class is canonical. No physical
spacetime, curvature, or agency claim is made or tested. No novelty claim: this is a repaired
execution of internal Wave-2/Wave-3 falsification designs; primary-source anchors for the
open-endedness vocabulary remain Hughes et al. (2024, arXiv:2406.04268 §2.1) and Banzhaf et al.
(2016, DOI 10.1007/s12064-016-0229-7) as recorded in Wave-2 `FALSIFICATION_PROGRAM_WAVE2.md` §7
(not re-fetched in this pass).
