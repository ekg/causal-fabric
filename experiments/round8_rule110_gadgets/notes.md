# Lane B2 — bounded Rule-110 periodic-background / glider / SLP checks for H1

**Status labels:** `proved`, `independently reproduced`, `numerically supported`, `conjectural`, `refuted`.
Everything in this lane is exact bounded integer/boolean enumeration or integer arithmetic; there is no floating point, random sampling, wall-clock claim, fitted exponent, or asymptotic conclusion from finite data.

## 0. Reproduction and artifacts

```bash
python3 -m experiments.round8_rule110_gadgets.run_all
python3 -m pytest -q tests/test_round8_rule110_gadgets.py
```

Artifacts:

- `experiments/round8_rule110_gadgets/r110.py` — tuple/bit-integer Rule 110 simulator, exact periodic-background cycle census, ether phase structure, bounded lab-frame glider census and extension, window/ring prediction and exact backward-cone accounting.
- `experiments/round8_rule110_gadgets/slp_blocks.py` — hash-consed binary-concatenation SLPs, binary-doubling repetition, phase-shifted periodic-prefix/suffix builder with one inserted seed, guarded expansion, point queries, declared bit accounting.
- `experiments/round8_rule110_gadgets/cts.py` — exact cyclic tag system simulator, program-table encoding and repeated-table decoding.
- `experiments/round8_rule110_gadgets/checks.py` — seven bounded verification batteries with exact counts/failures.
- `experiments/round8_rule110_gadgets/examples.py` — model record, H1/H110-ring coverage and obstruction records, ether phase arithmetic.
- `experiments/round8_rule110_gadgets/data/results.json` — deterministic results.
- `experiments/round8_rule110_gadgets/manifest.json` — SHA-256, byte count and parameters.
- `experiments/round8_rule110_gadgets/claims.tsv` — claim ledger.

Run time is about 3 s for `run_all` on the development machine. The committed results contain **58,519 exact checks and 0 failures** across seven batteries (self-verification of finite instances, not independent replication).

## 1. Objective, model and conventions

**Objective (lane B2).** Implement concrete small-scale periodic-background, block, glider or cyclic-tag/Rule-110 encoding checks bearing on H1 / `H110-ring` (Round-7 lane 7 Section 5.1 and Round-7B Section 6): background period, seed placement, target cell/horizon mapping, SLP encoding, and uniformity. Where the full Cook/Neary-Woods construction is too large, verify bounded components and record exact coverage/obstruction.

**Conventions.**

- Rule convention is the project convention `f_r(l,c,h) = (r >> (4*l+2*c+h)) & 1`, with Rule 110 = `r=110`.
- Ring dynamics is synchronous radius-one with periodic boundary; `predict_open_window` is the shrinking-window recursion on a length-`2T+1` slice, which equals the infinite-line prediction at the center because no outside cell enters the backward cone.
- The canonical H1 window is `N = 2*T_CA + 1`, target `i = T_CA`. On that window the backward cone never wraps at intermediate times: at time `s=T-j` the needed cells are `[j, 2T-j] ⊂ [0,2T]`; exact counts are `I=N` initial cells and `E=T^2` local rule evaluations.
- SLP accounting follows Round-7 lane 7: hash-consed binary-concatenation DAG, reachable nodes `g` counted, terminal node 3 bits, `cat` node `2 + 2*ref` bits with `ref = max(1, ceil_log2(g))`, root reference `ref` bits, length header `ceil_log2(N+1)` bits. Alternative encodings move small constants.
- The **ether** is `e = 00010011011111` (14 cells). It satisfies `F(e) = shift(e,10)`, `F^7(e) = e`, and `F^t(e)[i] = e[(i-10t) mod 14]` (verified for all `t<14`, all cells).
- **Bounded glider census** means a finite statement about seeds in a specified block length, horizon, ring and span caps; it is not a classification of all Rule-110 gliders.

## 2. What H1 and H110-ring require

H1 (Round-7 `experiments/round7_hardness/notes.md` §5.1; Round-7B `H110-ring`) asks that for Rule 110 and a simulated TM `M` on `x`, the Neary-Woods/Cook reduction be constructible in time polynomial in `|M|+|x|+log t` and produce:

1. a description of the initial configuration on the target light cone as a constant number of explicitly given periodic blocks (including zero padding) plus one explicit seed, with block/seed lengths polynomial and repetition counts at most polynomial in `|M|,|x|,t` (given in binary);
2. binary `i(t)`, `T_CA(t)` with `T_CA` polynomial in `t,|M|,|x|` and computable from binary representations in polynomial bit operations;
3. correctness `Pred_110(W(t), i(t), T_CA(t)) = M(x) accepts within t`.

`H110-ring` adds translation-invariant polynomial-space TM simulation on a ring of polynomial width in tape space for binary exponential `T`, and an exponential-space/time variant with an SLP seed+padding row.

The full Cook/Neary-Woods glider collision/compiler library and the TM → cyclic tag system → Rule-110 embedding are **not** implemented in this lane. The bounded components below support only the structural prerequisites of (1)–(2); they do not establish (3).

## 3. Exact verified components

### 3.1 Rule-110 periodic backgrounds and the ether (battery `background_census`, 1,355 checks)

`periodic_ring_cycle_census(p_max=14)` builds the functional graph of Rule 110 on `2^p` states for every `p=1..14`, finds all cycles exactly, filters to cycles whose representative has minimal spatial period `p`, and computes for each the smallest `q >= 1` with `F^q(a) = shift(a,s)` for some `s`. The identity `L = q * p/gcd(p,s)` is checked for every cycle.

Exact summary (`checks`, `0` failures):

| p | states | all cycles | minimal-period cycles | shift-orbit reps |
|---:|---:|---:|---:|---:|
| 1 | 2 | 1 | 1 | 1 |
| 2 | 4 | 1 | 0 | 0 |
| 3 | 8 | 1 | 0 | 0 |
| 4 | 16 | 3 | 2 | 1 |
| 5 | 32 | 1 | 0 | 0 |
| 6 | 64 | 3 | 2 | 1 |
| 7 | 128 | 2 | 1 | 1 |
| 8 | 256 | 6 | 3 | 2 |
| 9 | 512 | 13 | 12 | 3 |
| 10 | 1,024 | 15 | 14 | 6 |
| 11 | 2,048 | 13 | 12 | 4 |
| 12 | 4,096 | 11 | 6 | 2 |
| 13 | 8,192 | 2 | 1 | 1 |
| 14 | 16,384 | 15 | 13 | 6 |

- Across `p<=14` there are 67 minimal-period cycles. 36 have `q < L` (non-trivial spatial-shift/traveling-wave quotient) and 31 have `q = L` (only the trivial shift 0); all satisfy `L = q*p/gcd(p,s)`.
- The all-zero background is the unique `p=1` cycle: fixed (`L=1,q=1,s=0`).
- At `p=14` the ether `00010011011111` is one of 13 minimal-period cycles: `L=7`, `q=1`, `s=10`, spatial orbit size `14/gcd(14,10)=7`. Its 14 spatial shifts split into **two** temporal phase cycles of length 7 (even shifts and odd shifts); the shift orbit canonical string therefore appears in two cycles, recorded as `shift_orbit_cycle_count=2`.
- The ether phase formula `F^t(e)[i] = e[(i-10t) mod 14]` passes `14*14 = 196` cell checks and `196` shift-commutation checks. `F(e)=shift(e,10)` and `F^7(e)=e` both hold.
- Other small-period backgrounds exist (`p=4`: cycle length 2; `p=6`: length 9; `p=7`: length 14; etc.). Rule 110 is therefore not unique-background; a construction must name its background and phase explicitly.

### 3.2 Bounded rigid-defect ("glider") census on the ether (battery `glider_census`, 7,093 checks)

Caps: ring width `N=14*16=224`, seed center `112`, all 14 ether phases, seed block length `L=1..8` (7,028 nontrivial seeds after skipping the unchanged ether block), horizon `T=60`, defect span cap `50`, candidate times `t0 ∈ {0,5,10,20}`, `q<=20`, at least 30 exact rigidity checks per accepted seed.

A seed is accepted only if, for all `t0 <= t <= T-q`, the defect `D_t = x_t XOR ether_t` is non-empty, lies strictly inside the ring, has linear span `<=50`, and satisfies exact bitwise equality `D_{t+q} = shift(D_t,d)` with `|d|<=q`.

Results (exact, `0` failures):

- 211 accepted seeds; 1,256 seeds have empty defect at `T`.
- Per length: `L=1:0/14, L=2:0/42, L=3:0/98, L=4:2/210, L=5:11/434, L=6:24/882, L=7:55/1778, L=8:119/3570` (accepted/tested).
- **16 distinct normalized defect-cycle species** under the key `(q, d, canonical cyclic rotation of normalized defect shapes)`:
  - 13 species with `(q=3, d=2)` (lab speed `2/3`), defect sizes at `t0` from 3 to 15, minimum seed length 4 (seed `0111` at phase offset 12);
  - 3 species with `(q=7, d=0)` (stationary lab defect), defect sizes 6..10, minimum seed length 4 (seed `0101` at phase offset 11).
- **All 16 species obey the ether phase-lock constraint** `d ≡ 10q (mod 14)` (for `q=3`: `10*3=30≡2`; for `q=7`: `70≡0`).
- All 16 representative seeds extended exactly on a larger ring `N=448` for `T=120`, retaining their `(q,d)` and span `<=50` (`16/16`). No accepted defect wrapped the ring.

These are bounded kinematic prerequisites only: no glider collision table, no Cook labels/blocks A–L, and no asymptotic classification are claimed.

### 3.3 Target cell / horizon mapping, window lemma and phase arithmetic (`cone_and_window` 25,089 checks + `phase_arithmetic`)

- Exact backward-cone sets compared with the closed formula `E(N,T)=sum_{j=0}^{T-1} min(N,2j+1)`, `I=min(N,2T+1)` for all `N=1..9`, `T=0..7` (72 pairs, 144 equality checks).
- Window-cone geometry for `T=0..20`: canonical window `N=2T+1`, target `T` has **no backward-cone wrap**, `E=T^2`, `I=N`.
- Exhaustive Rule-110 window-vs-ring equivalence for `T=0..4`: all `2^(2T+1)` rows and all targets, 5,690 predictions, exact equality between full ring evolution and the centered shrinking window.
- Padding equivalence: all rows of ring width `2T+1+2m` (`T=0..4`, `m=1,2`, max width 13), 13,640 predictions, ring at center target equals open-window slice.
- Outside-cone flips: all rows of width `2T+3`, `T=1..4`, flipping either outside cell, 5,440 predictions invariant.
- Ether windows for `T=3..10` and all 14 phases: 112 ring-vs-open checks.
- H1 phase lattice: `F^t(e)[i]=e[(i-10t) mod14]`; with canonical target `i=T_CA`, target phase is `(5*T_CA) mod 14`. Since `gcd(5,14)=1`, this is a permutation of the 14 phases: any desired ether phase is reachable by adding `delta<=13` to `T_CA` (explicit adjustment table recorded). All 14 residues `(2*T_CA+1) mod 14` are odd and nonzero, so `N=2*T_CA+1` is never a multiple of 14.

### 3.4 Phase-shifted periodic-block + seed SLP encoding (`slp_encoding`, 24,100 checks)

The builder represents `bg[i]=block[(i+phase) mod p]` with one explicit seed inserted at `seed_pos` and arbitrary total length `N`, decomposing prefix and suffix as `full_repeats*block + partial_prefix` and concatenating with binary doubling.

- Small exhaustive battery: 2,424 row constructions across blocks `(0)`, `(0,1)`, `(1,0,1)`, `(0,1,1,0)`, the 14-cell ether; all phases; four seeds; `N=1..8`; all allowed seed positions. Expansions match the direct formula; every point query matches (14,112 queries); node counts stay under the declared `O(p+seed+log N)` bound.
- Huge rows built without expansion:
  - ether, `N=2*2^20+1` (22-bit N): 68 reachable nodes, 26 depth, 1,091 declared bits, max 10 query visits;
  - ether phase 13, `N=2^40+13` (41-bit N): 112 nodes, 47 depth, 1,814 bits, max 48 visits;
  - block `(0,1,1,0)` phase 2, `N=10^12+12345` (40-bit N): 66 nodes, 45 depth, 1,077 bits, max 46 visits;
  - constant block with seed, `N=2^32+7`: 69 nodes, 38 depth, 1,118 bits, max 39 visits.
- Binary-doubling repetition creates `0,1,2,3,5,26,43` nodes for `k=1,2,3,5,17,2^20+12345,2^40+7`, respectively, i.e. `O(log k)` and independent of `k` in the leading term.
- SLP cone prediction on small ether+glider-seeded rows (`T=1..6`, 4 phases, pad 0/1) matches brute-force ring evolution in all 144 checks; `2T+1` initial queries and visits bounded by `(2T+1)(depth+1)`.
- **Truncation subtlety:** because `N=2T_CA+1` is always odd while the ether block length is 14, full 14-block repetitions cannot tile the canonical H1 window by themselves. The builder therefore uses one truncated periodic prefix/suffix segment (or equivalently the seed absorbs a bounded remainder); this adds only `O(log N)` nodes and no asymptotic cost. Strict "full-block repetitions only with fixed even seed length" would be impossible for odd `N`, so the encoding convention in H1 should be read as allowing truncated blocks or a bounded remainder.

### 3.5 Uniformity arithmetic for H1(2) (`uniformity`, 544 checks)

For `k ∈ {8,16,24,32}` binary digits of `t` (`t=2^(k-1)`), overhead degrees `d ∈ {1,2,4,6}` and machine factors `m ∈ {1,2}`, we built actual SLP rows with `T_CA = m*t^d`, `N=2*T_CA+1`, target `i=T_CA`, seed length `4m`, seed position `T_CA/2` (no expansion):

- `T_CA` bit length is exactly `(k-1)d + bit_length(m)`; `N` bit length is one more; all sampled point queries (7 per row, 224 total) match the direct formula.
- Reachable node counts range `35..576` and remain below the analytic `O(p+seed+log N)` bound for every row; declared SLP bits range up to `12,833`; maximum query visits `196` (last row `k=32,d=6,m=2`, `T_CA` has 188 bits, `N` 189 bits).
- No loop over the repetition counts was used; construction only uses binary arithmetic and doubling.

This verifies the **arithmetic/encoding wrapper** of H1(2) for the listed finite ranges. It does not prove uniformity of the actual Cook reduction.

### 3.6 Cyclic tag system component (`cts`, 84 checks)

- Exact cyclic tag system semantics implemented (append on 1, delete front symbol, advance phase modulo number of appendants, halt when data empty).
- Hand-checkable trace for appendants `["1","0"]`, data `"1"`: `1 -> 1(phase1) -> 0(phase0) -> empty(halted)`, 3 executed steps.
- Trace consistency checked against direct stepping for three longer systems (33 trace entries total).
- Program-table encoding `[3-bit length][word]` roundtrip decoded every copy independently: 20 encode/decode checks.
- Repeated program-block SLP (`20`-bit program block repeated `R=1,2,5,2^30`) matches point formula; at `R=2^30` total length `21,474,836,480` has 46 nodes, depth 35, 663 declared bits and 36 max query visits.
- This is a bounded component of the Neary-Woods chain only; it does **not** implement the CTS → Rule-110 glider embedding.

## 4. Coverage and obstruction relative to H1 / H110-ring

| H1 / H110-ring item | This lane's status | Exact coverage | Remaining obstacle |
|---|---|---|---|
| periodic background (including zero) | bounded component verified | cycle census `p<=14`; ether `p=14,t=7`, phase cycles even/odd; zero fixed | actual Cook blocks A–L not implemented |
| seed placement | bounded component verified | SLP builder exhaustive small rows; 16 rigid glider species with seeds `L<=8` at all 14 phases; extended `T=120` | actual TM/CTS seed construction absent |
| binary repetition counts / SLP | bounded component verified | 2,424 small rows; huge `N` up to `2^40+13` and `10^12+12345`; `O(log k)` doubling; strict full-block representation needs truncation convention | actual H1 row never produced |
| target cell / horizon mapping | bounded component verified | exhaustive window/ring `T<=4`; padding/flip; `E=T^2,I=N`; phase permutation and `delta<=13`; glider phase lock | exact Cook output cell/time formulas not derived |
| uniformity `poly(|M|,|x|,log t)` | arithmetic wrapper verified | 32 actual SLP rows for `k<=32,d<=6,m<=2`, bit lengths/nodes/queries checked | actual Cook reduction uniformity (identical blocks, poly constructibility) not verified |
| H1 correctness `Pred=accept` | **not verified** | only toy ether+seed rows | full glider collision/compiler and TM→CTS→Rule110 simulation absent |
| H110-ring | **not refuted, not verified** | bounded components consistent; no counterexample found | translation-invariant gadget library, ring-width/time overhead proof absent |

**Status of H1/H110-ring:** unchanged — still **conjectural / external**. This lane finds no bounded obstruction or counterexample to the background/glider/phase/window/SLP/arithmetic prerequisites, and records the exact missing construction. The Round-7 conditional theorem (`H1 ⇒ M4 Rule-110 EXPTIME-hardness`) therefore receives bounded support for its structural premises but no unconditional proof.

## 5. Claims ledger summary

- `R8B2-01` (proved, bounded): periodic-background census and ether periods/phase split.
- `R8B2-02` (proved, bounded): 16 rigid localized defect species on ether; phase lock and extension.
- `R8B2-03` (proved, bounded): target/window/horizon mapping, cone counts, phase adjustment.
- `R8B2-04` (proved, bounded): periodic-block+seed SLP encoding, huge rows, truncation subtlety.
- `R8B2-05` (proved for wrapper): uniformity arithmetic and instance bit-length scaling.
- `R8B2-06` (proved, bounded): cyclic tag system component and repeated program-block encoding.
- `R8B2-07` (conjectural/open): H1/H110-ring remain unverified; no bounded refutation found.
- `R8B2-08` (proved self-check): all 58,519 bounded checks pass, 0 failures.

## 6. Strongest objections and limitations

1. **Bounded component checks are not H1.** The critical correctness step (a Rule-110 encoding of a universal TM) is absent; our toy rows are not machine encodings. No finite check can prove universal simulation.
2. **Glider census caps.** Seed length `<=8`, horizon `60` (extension `120`), span `<=50`, `q<=20`, `t0` in four values; species with larger minimal seeds or transients are missed; the 16 species are not claimed complete or named after Cook's A–H gliders.
3. **Background census caps.** `p<=14` only; Rule-110 periodic backgrounds at larger periods are not enumerated.
4. **Representational sensitivity.** The canonical `N=2T+1` window is odd, so an H1 block list must allow truncated periodic blocks or a bounded seed remainder; our SLP builder handles this, but an informal reading of adjacent full blocks would fail on parity.
5. **Uniformity checks are synthetic.** We verify the arithmetic wrapper for chosen polynomial families, not that the actual Cook reduction computes `T_CA`, block counts and phases from binary `t` in polynomial bit operations.
6. **Cyclic tag system not embedded.** The CTS component is an exact standalone simulator plus table encoding; it does not establish the Neary-Woods CTS → Rule-110 simulation.

## 7. Open risks and next steps

- Independent adversarial replication (lane B4) should re-run the census/species counts, test higher `seed_len_max`, alternative `t0`/span/`q_max`, and challenge whether any accepted species is a transient composite or a ring artifact.
- To remove H1 for Rule 110, obtain/implement the primary-source glider collision grammar and block tables, verify a small TM trace end-to-end, then replicate the arithmetic/phase/SLP checks on the actual reduction output.
- A cheaper intermediate kill-test: verify Cook's glider macro-rules (the finite collision table) in isolation on the ether and check that a small cyclic tag system simulation trace matches a direct CTS run.
- For `H110-ring`, the ring-width/time overhead bound and translation-invariance of the gadget layout remain unverified; a bounded gadget library with explicit width/time blowup would be the next concrete component.
