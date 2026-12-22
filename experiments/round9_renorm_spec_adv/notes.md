# Round-9 lane `round9-renorm-spec-adv` — adversarial audit of definitions, cost conventions and cross-lane consistency

Owner: `round9-renorm-spec-adv` (`experiments/round9_renorm_spec_adv/`,
`tests/test_round9_renorm_spec_adv.py`). Round: 9.
Status labels used: `proved`, `independently reproduced`, `numerically supported`,
`conjectural`, `refuted`.

This lane is an adversarial specification audit.  All computations use an
independent implementation in `core.py` (exact integer / GF(2) arithmetic, no
floating point, no random seed, no import of sibling lane modules).  Wave-1
lane files are read **only** as committed JSON / TSV / source files by the
read-only schema audit and cross-lane value checks.  No sibling lane file was
edited.

## 1. Declared model and independent rank derivation

Rule convention (checked against every audited lane): `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`.
Affine rules are `f(l,c,h) = e XOR a*l XOR b*c XOR c*h` with `(a,b,c)` and
constant `e`.  The 16 affine rules partition by `alpha = int(a)+int(c)` as:

- `alpha=0` (`a=c=0`): `{0, 51, 204, 255}`
- `alpha=1` (one-sided): `{15, 60, 85, 102, 153, 170, 195, 240}`
- `alpha=2` (two-sided): `{90, 105, 150, 165}`

Independent derivation of `r(w,T) = min(w, alpha*T + 2)` for the declared
open-port current-edge all-rows block (`u=(u_L,u_R)`, all `2^w` rows initial,
observations `y_0..y_T` for `T` input steps):

1. For two states `x, x'` driven by the **same** input word, the difference
   `d_t = x_t xor x'_t` obeys `d_{t+1} = A d_t`.  The affine constant `e` and
   the boundary-input injection cancel, so `b` changes `A` but neither `e` nor
   the input offset changes the observability row space.
2. Horizon-`T` behavioral equivalence is exactly the kernel of the stacked rows
   `C A^t` (`t=0..T`), where `C` has rows `e_0` and `e_{w-1}` (`e_0` only for
   `w=1`).
3. Cases:
   - `w=1`: `rank C = 1`, and `min(1, alpha*T+2)=1`.
   - `alpha=0`: `A=bI`; the `t=0` rows already give `e_0,e_{w-1}`, rank `min(w,2)`.
   - `alpha=1` (say `a=1,c=0`): `e_{w-1} A^t` is triangular with leading
     coefficient `1` on `e_{w-1-t}`, spanning `e_{w-1}...e_{w-1-T}`; `e_0 A^t=b^t e_0`
     adds one dimension when `T<=w-2`; rank `min(w,T+2)`.  The mirror case
     `a=0,c=1` is symmetric in `b` (note `b^t`, not `b`, appears).
   - `alpha=2`: `e_0 A^t` has leading coefficient `1` on `e_t`; `e_{w-1} A^t`
     has leading coefficient `1` on `e_{w-1-t}`.  The two triangular families
     span intervals of `T+1` basis vectors each; they are disjoint when
     `2T+2<=w` and cover all `w` basis vectors when `2T+2>=w`; rank
     `min(w,2T+2)`.

Exact independent checks (all in `data/results.json`):

- main grid (all 16 affine rules, `w=1..10`, `T=0..8`): **1440 checks, 0 failures**;
- coordinator piecewise agreement on the same grid: **1440 checks, 0 failures**;
- extended sparse grid (`w in {12,16,20,24,32}`, `T in {0,1,2,3,5,8,12,16}`):
  **640 checks, 0 failures**;
- direct trace-signature enumeration vs formula and vs the `C A^t` kernel
  predicate (`w=1..3`, `T=0..2`): **144 class-count checks and 1680 state-pair
  checks, 0 failures**;
- edge-case blocks: `w=1` **112 checks**, `T=0` **96**, `alpha=0` **224**,
  one-sided **392**, two-sided **196**, all 0 failures;
- `b`-independence **90 checks**, affine-complement (`e` toggle) partition
  equality **96 checks**, `w=1` two-tied-port vs one-bit-output partition
  equality **48 checks**, all 0 failures.

The formula is therefore *consistent* with the additive/horizon/coordinator
claims on the declared model.  Its boundary scope is narrow (below).

## 2. Boundary, output, initial-set and horizon edge cases

Exact witnesses found or independently reproduced (all exact integer/GF(2)):

| convention / claim | independent result | verdict |
|---|---|---|
| `open_zero_absorbing` vs `open_port` rank | **480 checks, 0 failures** (difference matrix identical) | consistent |
| clamped Dirichlet boundary | **192/480** mismatches; witness rule 90 `w=4,T=1` rank **2** vs formula **4** | additive claim reproduced |
| ring / reflecting declared grids | 2816 checks / 896 checks, **0 mismatches** | consistent (bounded) |
| ring / reflecting extended grid | `w<=32, T<=16` (3952 checks each), **0 mismatches** | numerically supported only; no all-scale proof |
| alternative outputs | next-edge additive **224/480**, left-edge **320/480**, full-state **184/480** mismatches | additive claims reproduced |
| fixed background (ADD-C8) | rule 204 `w=4,T=0`: all-rows **4 classes**, fixed row 0 **1 class** | reproduced |
| horizon reachability qualification | rule 51 `w=4` initial 0: unbounded reachable `{0,15}` (**2**), horizon-`T=0` reachable `{0}` (**1**) | needs qualification of additive `reachable_states_from` (unbounded) |
| post-update convention: additive `next_edge_pair` vs bench `post_edges` | additive uses rows `C A^{1..T+1}`; bench uses `C A^{1..T}` (empty at `T=0`) | **needs qualification**; witness rule 90 `w=2,T=0` q **4 vs 1**; `w=3,T=1` q **4 vs 2** |
| frame horizon `h` vs additive `T` | frame horizon `h` (outputs `y_0..y_{h-1}`) equals additive `T=h-1`; **144 checks, 0 failures** (rule 90 `w=3`: h=1 -> q=4 = T0 q; h=2 -> q=8 = T1 q) | needs index translation |

Boundary terminology is ambiguous across lanes: the model lane's `"open"`
means fixed-zero ports (`0` input bits, interface `2`), whereas the additive /
coordinator / geometry / natural-boundaries `"open"` / `"open absorbing"`
means explicit port inputs (`2` input bits, interface `4`).  For rule 90
`w=3` both give rank 3 (cancellation), masking the model difference.

## 3. Compose -> minimize, product vs global, temporal blocking

- Strict-compression criterion `beta=(a+c)T+2 < w1+w2` independently checked on
  **6144** cases (`w1,w2=1..8`, `T=0..5`) and the **2880**-case horizon grid:
  **0 failures**.  Witnesses: rule 90 `4+4,T=1` -> beta 4, local 8 bits,
  global 4 bits, compression 4; rule 102 `2+2,T=0` -> beta 2, local 4, global 2,
  compression 2; rule 90 `2+2,T=2` (beta 6 > 4) and `4+4,T=3` (beta 8 = w) -> 0
  compression.
- Qualification: "product state bits" is the **un-reminimized** product of the
  locally minimized quotient states.  Explicit raw-state witnesses: rule 90
  `3+3,T=1` local q=8 each (product 64 states = 6 bits) vs global q=16 (4 bits);
  the 64 raw global rows induce only 16 distinct horizons, and minimizing the
  product yields the global quotient.  Compression therefore measures the
  re-minimization step, not a defect of the product realization.  Same at
  rule 102 `2+2,T=0` (product 16 states vs global 4).
- Full-output temporal blocking: independent row-span scan **768 checks, 0
  failures** (blocked rows `C_tau (A^tau)^j` span `{C A^t : t=0..L-1}`).
  H-006 witness reproduced: rule 102 `w=4,tau=2,L=4`, full rank **4** vs
  block-boundary-only `y_0,y_2` rank **3**.
- H-007 cost table for rule 90 `w=8,L=8,T=7`, tau=1,2,4,8 independently
  recomputed and matched field-wise against horizon `results.json` (q=256,
  rank=8, `interface_bits_per_block=4*tau`, `table_entries=q*4^tau`,
  `program_bits_local=8+bit_length(w)+bit_length(tau)`,
  `clock_bits_explicit=ceil(log2 tau)`; all **64** field comparisons match).

## 4. Cost-convention divergences (exact witnesses, separated units)

All numbers below are exact under the declaring lane's own written formula.
They show that equal field names are not globally interchangeable; no single
lane's internal arithmetic is wrong.

| convention | exact witness | divergence |
|---|---|---|
| program/output table granularity | rule 90 `w=3` persistent quotient `q=8, state_bits=3, |U|=4, |Y|=4` | Moore table `q` output entries: additive/compose/bench/natural_boundaries **112** program bits; Mealy table `q*|U|` output entries: model/frame **160** program bits |
| table entry names | same quotient | transition/output entries `32/8` (additive/compose/bench), model `table_entries=64`, horizon transition-only `32`, natural boundaries output entries `16` |
| encoder table | identity `q=8=2^3` | compose **0** (identity encoding), bench/nonlinear **24** (`2^3*3`), natural canonical **0** / noncanonical **24**, additive **not charged** |
| encoder table | rule 90 `w=8,T=1`, `q=16`, physical `2^8` | compose/bench/nonlinear **1024**, natural noncanonical **64** (`q*r`), natural canonical **0**, additive **not charged** |
| `q=1` next-state index width | `q=1, state_bits=0`, 4 input entries | additive/frame `max(1,state_bits)=1` bit/entry -> **4** transition bits; model/compose/bench `ceil_log2(q)=0` -> **0** bits; Moore output entries **1** vs Mealy **4** |
| `w=1` output table | rule 0 `w=1,T=0`, `q=2`, realized outputs 2 | output table bits: additive/compose/natural **2** (effective 1 bit/symbol), bench **4** (declared 2-bit port), model Mealy **16**, frame Mealy **8**; program totals 10 / 10 / 10 / 12 / 24 / 16 respectively |
| clock/phase bits | horizon `T=0..4` | model explicit phase generator `ceil(log2 max(T,1))` = 0,1,1,2,2; compose/nonlinear `ceil(log2(T+1))` = 0,1,2,2,3; horizon/frame tau-block `ceil(log2 tau)` = 0,0,1,2,2; diverges at T=1,2,4 |
| layered state count | rule 90 `w=6,T=2`, level class counts `[4,16,64]` | model `layered_state_count=max=64` (6 bits); nonlinear `state_count=sum=84` (`ceil_log2=7`); nonlinear `clock_bits=2`, model explicit phase generator `1` |
| partition aggregates | rule 90 `N=4,T=1`, split `(2,2)`, `q_i=4,r_i=2` | natural-boundaries `state_bits=sum r_i=4`, `state_count_sum=8`, `ceil_log2(8)=3` (relation `state_bits=ceil(log2 state_count)` fails for partition aggregates) |
| external interface bits | single open block | compose `external_interface_bits_per_step=4` (2 in + 2 out); natural boundaries `external_interface_bits_per_step=2` (input end streams only) |
| local program encoding | `w=8,tau=2` / `w=1,tau=1` | horizon `8+bit_length(w)+bit_length(tau)` = **14** / **10**; compose `8+ceil_log2(width)` = **11** / **8** |
| `alpha=0` H1 wording | dyadic `w_k=2^k`, alpha=0 | sequence `[1,2,2,2]` at k=0..3: eventually constant 2, not literally constant on k>=0 |

## 5. Counterexample to an unqualified H-020 paraphrase

H-020 states the own-horizon product is sufficient when
`2*r(w/2,T_prev) >= r(w,T)`, "which for saturated ranks is
`alpha*(T - 2*T_prev) <= 2`".  The paraphrase holds only in the
beta-limited regime `r = alpha*T+2 < width`; it fails at width-saturated ranks.
Exact witness: rule 90 (`alpha=2`), `w_prev=4 -> w=8`, `T_prev=1 -> T=4`:
`r(4,1)=4`, `r(8,4)=8`, so `2*4=8 >= 8` holds, but
`alpha*(T-2*T_prev)=2*(4-2)=4 > 2`.  The actual sufficient condition remains
correct; only the unqualified algebraic paraphrase is refuted.

## 6. Schema / path / manifest / claims audit (read-only)

Audited 10 lanes (`round9_renorm_{model,compose,additive,nonlinear,frame,horizon,bench,geometry,natural_boundaries}`,
`round9_coord_horizon`).  All have `experiments/<lane>/core.py`, `run_all.py`,
`__init__.py`, `notes.md`, `data/results.json` and `tests/test_<lane>.py`;
every `results_sha256` and `source_sha256` hash matches committed bytes; all 9
lanes with `claims.tsv` have the exact 9-column header, valid status labels,
`round=9`, and the declared owner naming `round9-<lane>`.

Reported deviations (not edited): `round9_coord_horizon` has no `claims.tsv`
(major); `round9_renorm_model` and `round9_renorm_compose` manifest `lane`
fields use hyphens while directories use underscores; `round9_renorm_additive`,
`round9_renorm_geometry`, `round9_coord_horizon` omit `__init__.py` from
`source_sha256`; `round9_renorm_bench` adds a `files` map whose keys are
lane-relative (`data/cost_vectors.*`) rather than repo-relative; and
`round9_renorm_natural_boundaries/notes.md` uses the noncanonical phrase
"independently replicated" instead of "independently reproduced".
`round9_object_rule184` is outside this lane's declared audit set.

## 7. Verdict ledger and cross-lane value checks

`data/results.json["verdict_ledger"]` contains **30** audited
claims/conventions with verdicts `consistent` (14), `needs_qualification` (15),
`counterexample_found` (1).  Each entry carries its exact witness or reference.
`cross_lane_value_checks` performs **115** read-only field comparisons against
sibling committed JSON (additive counts, horizon formula/compression/blocking
cost table, compose timing distribution/encoder tradeoff/trace-only slab
counterexample, bench spot rows/post_edges q, nonlinear layered cost, frame
mirror counts) with **0 mismatches**.

## 8. Reproduction

```bash
python3 -m experiments.round9_renorm_spec_adv.run_all
python3 -m pytest -q tests/test_round9_renorm_spec_adv.py
```

`run_all` writes `data/results.json` and `manifest.json` (SHA-256 of
`data/results.json` and of all owned source/claim/notes/test files in
repo-relative form).  All reported computations are deterministic exact
integer / GF(2).

## 9. Limitations and open risks

- The additive rank derivation is proved for the declared open-port
  current-edge all-rows model; ring/reflecting positive scans remain bounded
  support (no counterexample found up to `w<=32, T<=16`, not a proof).
- Cost-convention findings are declared-encoding differences, not arithmetic
  errors; normalizing encodings would require a new cross-lane convention
  decision (out of this lane's scope).
- Schema findings are advisory and read-only; coord_horizon missing
  `claims.tsv` may be intentional for the coordinator baseline.
- Cross-lane checks cover the audited fields listed in `results.json`, not an
  exhaustive replication of every sibling scan or every proof.
- The H-020 counterexample addresses only the algebraic paraphrase; the main
  own-horizon product condition is independently reproduced.
