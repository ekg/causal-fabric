# Round-9 adversarial replication lane `renorm-adv`

Independent (second-route, no shared code) replication of the central additive
finite-horizon boundary-transducer rank theorem and of its dyadic
compose->minimize, temporal-blocking and H1-H4 regime corollaries.

Labels used: **independently reproduced** (second exact computational route to a
claim the target proves), **proved** (structural proof given here),
**numerically supported** (bounded exact scan only), **conjectural**,
**refuted** (exact finite counterexample).

## Verdict

**Replicated with no discrepancy.** Every declared count, formula, criterion,
regime label and named counterexample witness of the target lanes
(`experiments/round9_coord_horizon`, `round9_renorm_additive`,
`round9_renorm_horizon`, `round9_renorm_compose`) is reproduced by fresh code in
this lane, including the coordinator certificate's exact counts
**1440** rank checks (0 failures), **1280** composition cases and **860**
strict-compression cases, and the exact hash-binding of all four target
manifests. No claim of the target was refuted or needed qualification beyond the
qualifications the target lanes already state (and one interface clarification
below: the readout window).

Two convention reconstructions were needed and are recorded explicitly
(Section 6); neither changes any count or verdict.

## 1. Model (target convention, re-implemented from scratch)

- Rule table `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`; affine rules
  `f(l,c,h) = e ^ a*l ^ b*c ^ c*h` with `alpha = a + c` the ordinary integer sum
  in `{0,1,2}`.
- Open width-`w` block (`w >= 1`), state `x_t in GF(2)^w` (bit `i` = cell `i`),
  boundary stream `u_t = (u_L, u_R)`, ghost cells `x_{t,-1} = u_L`,
  `x_{t,w} = u_R`, readout `y_t = (x_{t,0}, x_{t,w-1})` (one effective bit at
  `w = 1`), all rows initial, horizon `T` observes `y_0..y_T` under input words
  of length `T`.
- Declared theorem: the horizon-`T` behavioural quotient has `2^r` classes with
  `r(w,T) = min(w, alpha*T + 2)`.
- Exact arithmetic only: GF(2) bitmask ranks, integer class counts; no floating
  point, no sampling, no wall-clock dependence.

## 2. Independent method (what makes this a replication, not a re-run)

Nothing is imported from the target lanes. Four mutually independent internal
routes are used, and they are cross-checked against each other:

1. **Rule-table difference operator.** `A` is derived by simulating the 8-bit
   rule table: `A e_j = F_R(e_j, 0, 0) ^ F_R(0, 0, 0)` (`core.difference_operator`).
   No matrix is written down from the target's formulas.
2. **Bitmask XOR-basis rank.** `core.gf2_rank` keeps rows in descending leading
   bit order and reduces with `min(cur, cur ^ b)` — a different algorithm and
   data structure from column-pivot elimination.
3. **Exhaustive trace quotient (no linear algebra).** `core.behavioral_quotient`
   enumerates all `2^w` rows and all `4^T` boundary words, simulates the rule
   table, and partitions rows by their complete output-trace signature. This is
   Myhill-Nerode equivalence computed directly (a second Route to the same
   numbers), and it is additionally compared partition-by-partition with the
   linear coset partition `core.kernel_quotient`.
4. **Explicit operator powers.** Temporal blocking uses `A_tau = A^tau`
   (repeated row propagation) and `A_tau^j`, not a copy of the one-step row
   list; the product-realization check replays behaviour with no ranks at all.

Supporting verification of the target's Lemma 1: `core.verify_difference_lemma`
checks `F_R(x,u) ^ F_R(x',u) = A (x ^ x')` for every row pair and every boundary
symbol directly on the rule table: **92,480 triples, 0 failures** (21,760 each
for open, ring, reflecting and clamped-Dirichlet modes, 5,440 for the fixed-zero
exterior). Affine constants and boundary feedthrough really do cancel in state
differences, which is what makes the quotient count depend only on `(C, A)`.

## 3. Rank theorem replication

| scan | grid | cases | failures |
|---|---|---|---|
| exact GF(2) rank vs `min(w, alpha*T+2)` (coordinator grid) | all 16 affine rules, `w=1..10`, `T=0..8` | **1440** | **0** |
| exact GF(2) rank, extension beyond the target grid | all 16 affine rules, `w<=24`, `T<=12` | **2240** | **0** |
| exhaustive output-trace quotient = `2^r` | `w<=4, T<=3` plus `w=5, T<=2` | **304** | **0** |
| kernel-coset partition = trace partition | same 304 cases | **304** | **0** |
| unbounded-horizon partition refinement = `2^r_inf` | `w=1..6` | **96** | **0** |
| `b`/`e` independence of the class count | 4 `(b,e)` per `(a,c)`, 384 cases | **384** | **0** |

- The target's unified form `min(w, alpha*T+2)` and its piecewise form agree at
  all 1440 points (0 differences), including the degenerate `w=1` case
  (`r=1`) and `T=0` (`r=min(w,2)`).
- Rule partition recomputed from the 256 rule tables: 16 affine rules,
  4/8/4 `independent_cells / one_sided / two_sided`
  (`{0,51,204,255}` / `{15,60,85,102,153,170,195,240}` / `{90,105,150,165}`),
  exactly as declared.
- **Status: independently reproduced.** The all-scale statement still rests on
  the target's structural row-span induction; this lane supplies a second exact
  computational route plus a bounded extension, not a new proof.

## 4. Compose -> minimize replication

**Criterion.** With `beta = alpha*T + 2` and a split `w = w1 + w2`,
`r_local = min(w1,beta) + min(w2,beta)` and `r_global = min(w,beta)`, so strict
compression holds iff `beta < w`, with the equality boundary at `beta = w`.

- 1280 exact product-vs-global cases (16 rules x `w1,w2 in {1,2,4,8}` x
  `T in {0,1,2,4,8}`), **860 strict-compression cases**, **0** criterion
  failures (`strict_compression` iff `beta < w1+w2`, and `compression_bits = 0`
  whenever `beta = w1+w2`).
- **Rank-free structural replay**: 288 cases (`w1+w2 <= 4`, `T <= 2`) where the
  composite horizon-`T` trace signature is shown to be a function of the local
  class pair: **0** replacement-invariance failures, **0** submultiplicativity
  failures, 144 strict cases. Submultiplicativity is therefore not just
  arithmetic on the closed form.
- Submultiplicativity grid `w1,w2 in 1..6`, `T in 0..4`: **2880** cases, **0**
  failures.
- Named witnesses all reproduce exactly: rule 204 `T=1, w=4, 2+2` -> local 4
  bits vs global 2 (compression 2); rule 102 `T=2, w=8, 4+4` -> 8 vs 4
  (compression 4); rule 90 `T=1, w=8, 4+4` -> 8 vs 4 (compression 4).
  Equality witnesses: rule 204 `T=0, 1+1` (2=2); rule 102 `T=0, 1+1` (2=2);
  rule 90 `T=1, 2+2` (4=4).
- Own-horizon fast-jump failure witness reproduces: rule 90, `4 -> 8`,
  `T_prev=0 -> T=2`: children at their own horizon give `2*2 = 4` bits but the
  scale-`k` global rank is `6`, so children must be re-minimized at `T_k`.

**Status: independently reproduced.**

## 5. Temporal blocking and regime classification

**Blocking (full outputs retained).** Block state `X_j = x_{j*tau}`, block
operator `A_tau = A^tau`, window `0..L-1` partitioned into blocks of length
`min(tau, L - j*tau)` with no padding.

- **1920** exact blocked-vs-one-step comparisons (16 rules, `w in {1,2,3,4,6,8}`,
  `tau in {1,2,3,4}`, `L in {1,2,3,tau,2*tau,3*tau,tau+1}` with `L <= 10`):
  **0** rank failures and **0** row-span failures (`span_equal`, not just equal
  ranks).
- **240** exhaustive blocked-transducer trace quotients (direct rule-table
  simulation, full block output word, `w<=3`, `tau*blocks <= 4`) coincide
  partition-for-partition with the one-step horizon `T = blocks*tau - 1`
  quotient: **0** failures.
- Sharpness: dropping intra-block outputs strictly loses observability — rule
  102, `w=4, tau=2, L=4`: full-output blocked rank 4, block-edge-only rank 3.
- Cost consequence, kept in separate units (rule 90, `w=8`, `L=8`, `T=7`,
  `r=8`, `q=256` for `tau in {1,2,4,8}`): state bits invariant; table entries
  `q*4^tau`; interface bits per block `4*tau`; `clock_bits_stationary = 0` while
  an explicitly supplied phase counter costs `ceil(log2 tau)` bits.

**Regimes.** Dyadic `w_k = 2^k`, `k = 0..10`, with exact rank cross-checks for
`k = 0..6`:

| class | `T_k=1` | `T_k=k` | `T_k=2^k` |
|---|---|---|---|
| `alpha=0` | `r_k=min(2^k,2)` H1 in all units | same, H1 | same, H1 |
| `alpha=1` | `r_k=min(2^k,3)` H1 in all units | `r_k=k+2` (`k>=2`): **H2** in state bits, state count `4*w_k` (polynomial) | `r_k=w_k`: **H3** in state bits, **H4** in state count/table entries (`2^{w_k}`) |
| `alpha=2` | `r_k=min(2^k,4)` H1 in all units | `r_k=2k+2` (`k>=3`): **H2** in state bits, state count `4*w_k^2` (polynomial) | `r_k=w_k`: **H3** bits / **H4** count |

0 closed-form failures against the target's declared forms; exact growth
predicates recorded per unit; `r_k <= w_k` holds in every row (state bits are
never exponential in width — H4 is strictly a state-count/table statement).
Growth labels are derived by exact integer predicates (`core.classify_tail`) on
the exact sequences, with the declared tail onset `k = 3`, not by inspection.

**Status: independently reproduced.** Both are corollaries of the proved closed
form and are not independent scaling evidence for it.

## 6. Adversarial attempts and exact verdicts

| variant | scan | result | witness |
|---|---|---|---|
| next-edge readout `y_t = out(x_{t+1})` | 480 cases (`w<=6, T<=4`) | **refuted**: 224 mismatches | rule 90 `w=3,T=0`: rank 1 vs formula 2; rule 0 `w=2,T=0`: rank 0 vs 2 |
| left-edge-only readout | 480 | **refuted**: 320 mismatches | rule 102 `w=2,T=0`: rank 1 vs 2 |
| full-state readout | 480 | **refuted**: 184 mismatches | rule 90 `w=4,T=0`: rank 4 vs 2 |
| clamped Dirichlet (open update, then pin coordinates `0` and `w-1` to zero) | 480 | **refuted**: 192 mismatches | rule 90 `w=4,T=1`: rank 2 vs 4 (also rule 15 `w=3,T=1`: 2 vs 3) |
| open block, fixed-zero exterior (no input stream) | 480 | **unchanged**: 0 mismatches (exact: the difference operator is the open `A`; only the input alphabet changes) | — |
| ring / periodic `x_{t,-1}=x_{t,w-1}`, `x_{t,w}=x_{t,0}` | 2816 (`w<=16, T<=10`) | **numerically supported**: 0 mismatches, no proof offered here | — |
| reflecting `x_{t,-1}=x_{t,0}`, `x_{t,w}=x_{t,w-1}` | 896 (`w<=8, T<=6`) | **numerically supported**: 0 mismatches, no proof | — |
| fixed background initial row 0 | 192 (`w<=4, T<=2`) | **refuted** as a transfer: 140 cases differ, 52 coincide | rule 204 `w=4,T=0`: 1 reachable row, 1 class vs 4 all-rows classes |
| shifted readout window `y_0..y_{T-1}` | rule 90, `w=8` | the "+2" is convention: `min(w,2T+2)` for `y_0..y_T` vs `min(w,2T)` for `y_0..y_{T-1}` (2 vs 0, 4 vs 2, 6 vs 4, 8 vs 6) | — |
| nonlinear rules (scope bound) | 240 rules, `w<=3, T<=1` | 64/240 have a **non-power-of-two** quotient; witness rule 1, `w=3, T=1` -> 7 classes; 176 coincide with some `alpha` on that small grid, so small scans cannot delineate the affine class | rule 1 `w=3,T=1` |

Every mismatch count and every named witness of the target lanes is reproduced
exactly (224 / 320 / 184 / 192 / 0 / 2816-0 / 896-0 and all five witnesses).

### Convention reconstructions (recorded, no count affected)

1. **Blocking `L` grid.** The target declares "1920" blocked comparisons and the
   rule `L in {1,2,3,tau,2*tau,3*tau,tau+1} clipped to <= 10`. Dropping (rather
   than clamping to 10) the value `3*tau = 12` at `tau = 4` yields 20 distinct
   `(tau, L)` values per rule and width, i.e. exactly 16 x 6 x 20 = 1920. This
   lane uses that convention (`L <= 10` kept, larger values dropped).
2. **Next-edge word length.** With `y_t = out(x_{t+1})` for `t = 0..T` the
   input word must have length `T+1`; the trace-quotient route uses `T+1`
   symbols while the current-edge route uses `T`. The rank route uses rows
   `C A^1 .. C A^{T+1}` in both lanes.

## 7. Coordinator certificate reproduction and hash binding

- `core.verify_target_manifests` recomputes the SHA-256 of every
  `data/results.json` and every declared source file for all four target lanes:
  results hashes match for `round9_coord_horizon`, `round9_renorm_additive`,
  `round9_renorm_horizon`, `round9_renorm_compose`; **0 source mismatches, 0
  missing files**.
- `core.compare_coord_horizon` re-derives, in this lane's own code, the
  coordinator's `run_all` semantics:
  - affine rules 16; rank checks **1440**, failures **0**;
  - composition cases **1280**, strict-compression cases **860**;
  - all six `regimes` fields (`rule`, `alpha`, `H1_constant`, `H2_log`,
    `H3_boundary`, `H4_rapid`) compare equal to the committed JSON.
  `count_mismatches = {}`, `regime_field_mismatches = []`, `exact_match = true`.
- Targets are read as data files only; no target module is imported anywhere in
  this lane.

## 8. Scope, open risks

- **Replicated scope.** All statements are for the 16 affine radius-one ECA
  rules, open width-`w` block with declared boundary input ports, current-edge
  output pair, all-rows initial set, finite horizon `0..T`, exact GF(2)
  arithmetic. The target's structural proof remains the all-scale argument; this
  lane's bounded scans (even the extended `w<=24, T<=12` grid) are supporting
  only.
- **Do not over-read.** (i) Ring and reflecting coincidences are bounded exact
  scans, not theorems; (ii) H4 is a state-count/table statement, never a
  statement about state bits; (iii) H2 state bits coexist with polynomial state
  counts; (iv) the formula is not a nonlinear result (rule 1 `w=3,T=1` has 7
  classes); (v) the readout window (`T+1` readouts) is part of the interface.
- **Open risks.** Ring/reflecting agreement could be a finite-range accident;
  the `alpha=0` ring case is elementary (`A = bI`) but `alpha=1,2` are unproved;
  the declared dense-table cost encoding is one encoding, not a hardware bound;
  the clamped-Dirichlet refutation depends on the exact clamping definition
  (pin state coordinates) and should not be quoted as "absorbing boundaries
  break the formula" in general, since fixed-zero ghost cells preserve it
  exactly.
- **No new positive claim** is asserted in this lane; it is a replication lane.

## 9. Reproduction

```bash
python3 -m experiments.round9_renorm_adv.run_all
python3 -m pytest tests/test_round9_renorm_adv.py -q
```

`run_all` writes `data/results.json` and `manifest.json`
(`results_file = "data/results.json"`, `results_sha256`, and repo-relative
`source_sha256` for `__init__.py`, `core.py`, `run_all.py`, `notes.md`,
`claims.tsv` and `tests/test_round9_renorm_adv.py`). Runtime is about 2 s; all
computations are deterministic exact integer / GF(2) arithmetic.
