# Round 9 report — emergent computational structure and the computational renormalization group

**Goal:** `mxyix18n-ylh23w`. **Round-9 lanes:** 20 subagent lanes (14 wave-1 + 6 wave-2), all merged into `main`; 19 experiment/source worktrees plus one Lean lane and one source-audit lane.
**Status labels:** `proved` (complete proof or exact checker/certificate over the declared model), `independently reproduced` (second route/implementation), `numerically supported` (bounded exact scan only), `conjectural`, `refuted` (explicit witness against a stated claim). Bounded scans never imply asymptotic theorems.

---

## 0. Bottom line (strongest defensible answer)

1. **Selected frontier theorem (complete, independently replicated, source-audited):** for every affine GF(2) radius-one ECA rule with linear part `(a,b,c)` and affine constant `e`, block width `w>=1`, external boundary stream `u=(u_L,u_R)` at ghost cells `x_{-1}=u_L`, `x_w=u_R`, current-edge output `y_t=(x_{t,0},x_{t,w-1})` (w=1 ports tied), all `2^w` rows initial, horizon `y_0..y_T`:
   \[
   r(w,T)=\min\bigl(w,\ (a+c)T+2\bigr),\qquad \#(\text{horizon-}T\text{ behavioral quotient})=2^{r(w,T)},
   \]
   with `alpha=a+c` the ordinary integer in `{0,1,2}` (16 affine rules split 4/8/4; `b` and `e` do not affect the rank). The rank formula has a complete row-span/induction proof (`ADD-C1`/`ADD-C2`), 1440 exact GF(2) rank checks and 480 independent Mealy-partition checks, 0 failures, and was independently re-derived by fresh code (`ADV-C1`, `SADV-C1`).
2. **Iterated compose→minimize (CRG):** spatial composition is submultiplicative, `r(w1+w2,T) <= r(w1,T)+r(w2,T)`; the product of locally minimized subblocks uses `r(w1,T)+r(w2,T)` bits and is strictly compressed by global minimization iff `beta=(a+c)T+2 < w1+w2` (checked 2880 cases + 6144 independent cases, 0 failures; `ADD-C9`, `H-008`, `SADV-C5`). Under dyadic scales `w_k=2^k` and declared schedules `T_k=1,k,2^k`, the four classical regimes are exact: H1 constant (fixed `T`), H2 logarithmic state bits (`T_k=k`; state count polynomial), H3 boundary-proportional state bits (`T_k=w_k`), H4 rapid state count/table entries (`q=2^{w_k}`; state bits still `<=w_k`). H5 weak rank-profile recurrence is proved; the strong operational form is only partial (Frobenius identity proved/checked; open blocks fail strong H5; ring setting is partial). **Cost units are kept separate in every statement.**
3. **Constructive object discovery:** bounded algorithms taking only the rule and observations derive and certify persistent moving regions — Rule 184 `10` particle (`w=2,v=1`, minimal quotient `q=3`), Rule 54 ether glider (`W_t=[1+t,2+t]`, period 2, minimal quotient `q=4`), Rule 110 ether glider (`w=7`, lab velocity `2/3`, temporal period `3`, displacement `2`, minimal window width 7 by exhaustive offset scan, ether `00010011011111` period 14/shift 10) — with exact boundary-stream hashes, moving-frame boundary transducers, sensor/actuator/memory/environment extraction, alternative boundary/speed/frame comparisons and negative controls. Replicated by fresh code (`ADV-01..ADV-16`) and intervention semantics (`OI-01..OI-12`).
4. **Scale/frame/geometry/natural-boundary results:** mirror covariance and Galilean-boost non-invariance witnesses; time-origin and temporal-blocking invariance under stated hypotheses; coarse-graining commutes with minimization iff constant on behavioral classes (with exact 494/4608 counterexamples); natural-boundary cost criteria are objective-dependent and degenerate (no nontrivial boundary beats the single block under the declared additive combined cost on the tested scan), with non-confluent greedy coarsening.
5. **Adversarial and novelty audits:** the central theorem/certificates are independently replicated; the source audit finds every ingredient prior (observability rank, CA coarse-graining/RG, causal states/local causal states, automatic glider/particle detection and catalogs, causal emergence, lightcone-frame dependence), so the honest novelty verdict is **partially novel at most** — exact finite-horizon boundary-transducer cost/certificate statements and exact finite regime witnesses, not the concepts. Broad "first introduced in Round 9" novelty claims are **refuted** (`R9-C43`–`R9-C47`).

---

## 1. Model, interfaces, replacements, cost tuple, hypotheses

Canonical declarations (see `experiments/round9_renorm_model/notes.md`, `M01`–`M11`, and `GOAL_SPEC.md` G4):

- **Rule/field:** ECA convention `f_R(l,c,h) = (R >> (4*l+2*c+h)) & 1`; affine rule `f(l,c,h)=e XOR a*l XOR b*c XOR c*h` over GF(2), linear part `(a,b,c)`, constant `e`; `alpha=a+c` integer in `{0,1,2}`. Nonlinear rules are scanned separately (no GF(2) rank law).
- **Region/interface:** block width `w>=1`, state `x_t in GF(2)^w`, boundary stream `u_t=(u_L,u_R)` injected at ghost cells `x_{t,-1}=u_L`, `x_{t,w}=u_R`; current-edge output `y_t=(x_{t,0},x_{t,w-1})` (w=1: two ports read one bit). Horizon `T` observes `y_0..y_T`; all input words of length `T`.
- **Initial state set:** all `2^w` rows by default; fixed background/singleton is a distinct restricted initial set and can collapse quotients.
- **Boundary models:** open-port (external inputs), open-fixed-zero (ports fixed 0; same difference operator, 0 input alphabet), ring/periodic, reflecting, clamped Dirichlet (open update then pin edge cells); each claim names its model.
- **Allowed replacements:** deterministic finite Mealy transducers with the same declared interface/initial set; behavioral quotient (Myhill–Nerode) replacement preserves external behavior (`RC-1`, `RC-8`, Lean `quotient_replacement_invariance`).
- **Cost tuple (never collapsed):** quotient state count `q`, `state_bits=ceil log2 q`, input/output alphabet bits, transition/table entries, program bits under an explicitly declared encoding, interface bits per step, clock/phase bits (`0` for time-invariant static transducers; `ceil log2` phases charged separately when an explicit clock is supplied), encoder/table and wiring costs separate.
- **Composition / coarse-graining / frames:** spatial gluing (port feedback), temporal cascade with handoff port, block merge then minimization, temporal blocking `tau` (full block outputs), Galilean boost `(x,t)->(x-vt,t)`, mirror/reflection, time-origin shift, spatial coarse-graining map `pi:{0,1}^w->alphabet`, observation maps.
- **Hypotheses H1–H5:** H1 constant normalized minimal state/cost; H2 logarithmic state growth; H3 boundary-proportional growth; H4 rapid/full-state realization; H5 recurrence/universality — each measured by the declared cost coordinate and scaling schedule.

---

## 2. Selected frontier theorem: additive boundary-transducer quotient and CRG

### 2.1 Theorem 1 (`ADD-C1`, `ADD-C2`; proof in `experiments/round9_renorm_additive/notes.md`)

Let `A` be the `w×w` GF(2) matrix with `A[i,i]=b`, `A[i,i-1]=a` (`i>=1`), `A[i,i+1]=c` (`i<=w-2`), and `C` the current-edge output map (rows `e_0^T`, `e_{w-1}^T`; one row for `w=1`). For two trajectories under the same input word, the difference `d_t=x_t+x'_t` satisfies `d_{t+1}=A d_t` (inputs and `e` cancel), so `x~_T x'` iff `C A^t d_0=0` for `t=0..T`, and the quotient has `2^{r(w,T)}` classes with `r(w,T)=rank(C,CA,...,CA^T)`.

- `w=1`: `C` has one row and `e_0^T A^t=b^t e_0^T`, so `r=1=min(1,alpha T+2)`.
- `a=c=0` (`alpha=0`): `A=bI`; rows stay in `span{e_0,e_{w-1}}`, rank `2=min(w,2)` for `w>=2`.
- exactly one of `a,c` is 1 (`alpha=1`): after reflection assume `a=0,c=1` (upper shift); `e_0^T A^t` has support in `{0..t}` with coefficient 1 on `e_t` (unique all-+1 walk) so spans `e_0..e_min(T,w-1)`; the right-edge row stays in `e_{w-1}`; union rank `min(w,T+2)`. (Integration erratum: the original lane text printed the orientation as `a=1,c=0` while displaying the upper-shift formula; the reflection symmetry makes the statement identical with `a=0,c=1`. The claim and proof are unchanged; `SADV-C1` independently re-derived the correct orientation.)
- `a=c=1` (`alpha=2`): `e_0^T A^t` has support in `{0..t}` with leading coefficient 1 on `e_t`; symmetrically for the right edge; the two intervals `[0,T]` and `[w-1-T,w-1]` give rank `min(w,2T+2)`.

Unified: `r(w,T)=min(w,(a+c)T+2)` for all `w>=1,T>=0`; quotient cardinality `2^r`, independent of `b` and `e` (quotient transition tables may depend on them). Affine rule partition: `alpha=0`: `{0,51,204,255}`; `alpha=1`: `{15,60,85,102,153,170,195,240}`; `alpha=2`: `{90,105,150,165}`.

### 2.2 Exact checks and independent replication

- `experiments/round9_renorm_additive/data/results.json`: 1440 exact GF(2) rank checks (`w=1..10`, `T=0..8`, all 16 rules, 0 failures), 480 explicit Mealy partition-refinement checks (`w=1..6`, `T=0..4`), 96 infinite-horizon stabilisation checks, 2880 submultiplicativity checks — 0 failures.
- `experiments/round9_coord_horizon/` (coordinator baseline): 1440 rank checks, 1280 composition cases, 860 strict-compression cases; hash-bound and reproduced.
- `experiments/round9_renorm_horizon/`: 2080 formula rank checks, 240 behavioral-quotient kernel checks, 1920 temporal-blocking rank/span checks, 7680 block-simulation checks, 2880 compression checks, 0 failures.
- `experiments/round9_renorm_adv/` (fresh non-importing implementation): 2240 extended rank cases, 304 behavioral-quotient partition checks, 384 `b`/`e` independence checks, 21760 difference-lemma triples per boundary model, 1280 compose→minimize cases — 0 failures; verdict `independently reproduced` (`ADV-C1`–`ADV-C7`, `ADV-C12`).
- `experiments/round9_renorm_spec_adv/`: 1440 + 640 independent rank checks, 6144 compose-criterion cases, 768 blocking checks, 115 cross-lane numeric field comparisons (0 mismatches), 30 ledger entries (14 consistent, 15 needs qualification, 1 counterexample found).

### 2.3 Compose→minimize and the dyadic CRG regimes (`ADD-C9`, `ADD-C10`, `H-008`–`H-020`)

- **Submultiplicativity:** `r(w1+w2,T) <= r(w1,T)+r(w2,T)` and `q(w1+w2,T) <= q(w1,T)q(w2,T)` (product realization + Theorem 1 inequality; 2880 + 6144 checks).
- **Strict compression criterion:** with `beta=(a+c)T+2`, strict compression under a split `w=w1+w2` iff `beta<w`; equality boundary `beta=w`; compression size `min(beta, w-beta)` for equal dyadic splits.
  - Witnesses: Rule 90 `4+4,T=1`: `beta=4<8`, local product 8 bits vs global 4 bits (compression 4); Rule 102 `2+2,T=0`: local 4 vs global 2; equality Rule 90 `4+4,T=3` (`beta=8=w`).
- **Dyadic schedules `w_k=2^k`:** `r_k = min(2^k, alpha*T_k+2)`.
  - `T_k=1` (constant): H1 — `alpha=0` constant 2 (`k>=1`), `alpha=1` constant 3 (`k>=2`), `alpha=2` constant 4 (`k>=2`); state bits, state count and table entries all bounded; normalized `r_k/w_k -> 0`.
  - `T_k=k` (log): H2 in **state bits** — `alpha=1`: `k+2` (`k>=2`), `alpha=2`: `2k+2` (`k>=3`); state count is polynomial (`4w_k` / `4w_k^2`), not logarithmic.
  - `T_k=w_k=2^k` (linear): H3 in **state bits** (`r_k=w_k`), H4 in **state count/table entries** (`q_k=2^{w_k}`, entries `4*2^{w_k}`, declared table program bits `4 w_k 2^{w_k}`); state bits remain `<=w_k`.
  - `T_k=w_k/2`: for `alpha=2`, `r_k=w_k`; for `alpha=1`, `r_k=w_k` for `k<=2` and `w_k/2+2` for `k>=3`.
- **Refuted regime statements (`H-015`–`H-019`):** fixed-`T` linear growth of state bits is false (Rule 90 `T=1`: `r=4` for `w=4..64`); H4 does not mean superlinear state bits (`r<=w`); universal strict minimization is false (width 1 all `T`; width 2 all `T`); full-output blocking does not change persistent state count; H2 state bits do not imply logarithmic state count. `H-020`'s paraphrase "saturated sufficient condition `alpha(T-2T_prev)<=2`" is false when saturation is width saturation (Rule 90 `w/2=4 -> w=8`, `T_prev=1 -> T=4`: `r(4,1)=4`, `r(8,4)=8`, product `2*4=8` is sufficient but `alpha(T-2T_prev)=2` condition as stated does not encode the width-saturation case; `SADV-C9`).
- **H5 (self-similarity/universality; `SS-C1`–`SS-C15`):**
  - Proved Frobenius identity for commuting shifts over GF(2): `A^{2^k} = a L^{2^k} + b I + c R^{2^k}`; on a ring of width `N | 2^k` the operator collapses to `(a+b+c mod 2) I`; on one-sided open blocks it holds exactly; for two-sided open blocks the truncated shifts do not commute and an explicit boundary anomaly `diag(1,0,...,0,1)` appears (`A_w^2 = bI + L_w^2 + R_w^2 + diag(1,0,...,0,1)`).
  - Weak H5 (rank-profile recurrence) proved; exact dyadic doubling defect `r(2w,2T)=2 min(w,alpha T+1)` with defect in `{0,1}`.
  - Strong H5: on rings/infinite line the decimated ring map satisfies `Phi o T_N^{2^k} = T_m^{e'} o Phi` (exact equivariant factor, with small-width and ring-wrap caveats); on open blocks strong H5 fails (`SS-C10`); full operational universality of minimal quotient transition/output tables across scales is **not** established (`SS-C15`, conjectural).
  - Affine-constant transport: time doubling maps `e` by `s=a+b+c mod 2` (Rule 15 -> 240; `SS-C5`).

### 2.4 Temporal blocking (`H-004`–`H-007`)

Full-output `tau`-blocking (block state `X_j=x_{j*tau}`, block operator `A^tau`, stacked output `C_tau`) preserves the horizon quotient rank exactly (1920 span checks + 7680 simulation checks, 0 failures). Cost coordinates separate: state bits/count invariant; interface bits per block scale `4*tau` (per-step average 4); uncompressed table entries `q*4^tau`; declared local program bits `8 + bitlen(w) + bitlen(tau)`; explicit clock bits `ceil log2 tau` charged separately. Dropping intra-block outputs loses rank: Rule 102 `w=4,tau=2,L=4` full rank 4 vs boundary-only rank 3 (`H-006`).

### 2.5 Sensitivity / scope boundary (exact counterexamples within the additive lane)

- Next-edge output `y_t=(x_{t+1,0},x_{t+1,w-1})`: 224/480 mismatches; witness Rule 90 `w=3,T=0`: rank 1 vs formula 2 (Rule 0 `w=2,T=0`: 0 vs 2).
- One-sided output `y_t=x_{t,0}`: 320/480 mismatches; Rule 102 `w=2,T=0`: 1 vs 2.
- Full-state output: 184/480 mismatches; Rule 90 `w=4,T=0`: 4 vs 2.
- Clamped Dirichlet: 192/480 mismatches; Rule 90 `w=4,T=1`: 2 vs 4.
- Fixed background: Rule 204 `w=4,T=0`, initial row 0: 1 reachable state vs 4 all-rows classes.
- Open-fixed-zero keeps the rank (480/480); ring/periodic (2816 checks) and reflecting (896; extended 3952 per boundary) match on declared bounded grids — **numerically supported only**, no all-scale proof.

---

## 3. Constructive object discovery

### 3.1 Rule 184 (`experiments/round9_object_rule184/`)

- The repo convention yields `f_184 = (l&~c)|(c&h)|(l&h)` (traffic rule). Seed `{0}` on the zero-padded infinite line has row `{t}` at time `t` (proved by induction; checked `t=0..16`).
- Moving region `w=2,v=1,anchor=0`: window word constant `10`, velocity `+1`, period 1, external input offsets `{w,w+1}` (`{2,3}` for `w=2`), boundary streams constant `"00"`/`"10"`, spacetime hash `6160a7d7...` (full hashes in `data/results.json`).
- Minimal boundary transducer: reachable states `{01,10,11}` (3 of 4 words; `00` unreachable), `q=3`, `state_bits=2`, `output_bits=2`, `interface=4` bits/step, 12 transition entries, declared table program bits 48, clock bits 0. Leading-bit readout merges `{01,11}` to `q=2`.
- Bounded discovery scan (widths 1..4, velocities -2..2, max_period 3, horizon 16; 710 candidates) returns exactly 10 moving records, all `v=1,p=1`; width 1..4 all rigid at `v=1` (window width is not identified by rigidity alone; `10` vs `1`/`01` is partly a bundling choice, preserved as the strongest objection).
- Sensors/actuators/memory/environment: every input bit individually sensitive; minimum input alphabet 3 symbols (2 bits); output readout state-controlled; residual memory 2 bits for full-word readout (input/output alone insufficient: states `10` and `01` under the same `00,00,...` stream keep different outputs); environment one-sided ahead `{w,w+1}`, robustness boundary explicit (`10` persists under 3/4 input pairs; knocked to `11` only by `(1,1)`).
- Adversarial comparisons: static frame `v=0` decays `10->01->00->00...`; wrong speeds no match; far/behind static windows see only `00`; interaction cases `11`, `101`, `1011` (exact sensor-trigger witness `10 --(11)--> 11`); negative/sign controls: empty seed 0 records, Rule 0 0 records, Rule 204 all static `v=0`, Rule 170 all `v=-1`, Rule 90 raw rigidity 48/34 records but localization filter 0 (rigidity alone false-positives on light-cone edges), all-ones-background hole moves `v=-1`.

### 3.2 Rule 54 (`experiments/round9_object_rule54/`)

Rule 54 equals `(l|h)^c`; periodic ring `N=64`; rule-derived background enumeration finds 5 cycles (ethers `0001` period 4 temporal 4 and its shift, plus `0011`, `0110`, `0`). Constructive discovery accepts exactly one bounded nonempty defect trajectory `D_t={1+t,2+t}` (`max_defect_cells=2`; next best 30); glider `W_t=[1+t,2+t]` (`w=2,v=1,anchor=1`), window words `11,00,11,00,...` (period 2), input stream `10`, minimal boundary transducer `q=4` (2 state bits; leading-bit readout `q=2`), spacetime hash `2350cbce...`. Adversarial alternatives (static, wrong speed, other widths, anchors) and negative controls included; discovery caps declared (`ring 64, steps 20, max spatial/temporal period 4, max defect cells 4, max displacement 6, widths 1..4, velocities -2..2`).

### 3.3 Rule 110 (`experiments/round9_object_rule110/`)

- Pure-shift background census (p<=16, 197 checks) discovers the ether `00010011011111` (`p=14`, shift `s=10`, temporal period 7; `F^t(word)[i]=word[(i-s t) mod 14]`, 98 checks, 0 failures).
- Bounded seed scan on ring `N=1120` (1680 non-trivial seeds; all 14 phases; horizon 50; caps in `manifest.json`) accepts 37 and finds 6 rigid moving species; 1643/1680 rejected; 0/14 single-cell seeds accepted; Rule 30 control 0/120; 32 deterministic random rows have 0 accepted translations.
- Selected glider certificate: seed `0111` at positions `572..575`, frame schedule `a_t=569+floor(2t/3)` (increments `[0,1,1]`), lab velocity `2/3`, temporal period `q=3`, displacement `d=2`, exact identity `X_{t+3}=shift_2(X_t)` (58 checks, 0 failures), window cycle `['1110111','1011101','1101110']`, ether phase-lock displacement `-28` per 3 steps, hashes recorded (`comoving_window_cycle_sha256 002dd2c3...`, `boundary_stream_sha256 a294191f...`).
- Minimal moving window width is exactly 7 (exhaustive offset scan `[-64,64]` over all 3-step integer schedules with total displacement 2; witness offsets `[0,-3,-2]`, increments `[-3,1,4]`). Frame comparison: rest frame `v=2/3` keeps required window width constant at 7 for horizons 3,6,9,12; stationary lab frame needs 8,10,12,14; all other tested velocities grow.
- Block transducer (q=3,d=2,w=7; 6 input bits / 6 output bits): Moore quotient over all 128 states and 64 inputs is 128 states (7 bits; 2 refinement iterations); output bit necessity scan `[64,111,127,128,128,128]` (bits 3,4,5 individually redundant at that readout); input bit 0 (single trailing boundary cell) has zero influence on next window (`[False,True,True,True,True,True]`), refuting a claimed necessity; 6 discovered species have minimal widths 7,12,12,15,15,16; the selected `(3,2)` species is uniquely smallest; the ether frame at velocity 10 is refuted as an admissible shrinking-window boundary.
- Sensors/actuators/memory/environment: right/leading input bits 1..5 influence future outputs from lag 1 with 40,40,39,38,35 influenced (lag,output) channels; actuator/state-control and residual memory analyses given; environment dependencies and fixed-point landscape recorded.

### 3.4 Object theory, interventions and identifiability (`object_theory`, `object_intervention`, `object_adv`)

- **Definitions (`OT-01`–`OT-15`):** declared moving-frame object `R_t={a+speed*t+i mod N, i<width}` with open-boundary moving-frame transducer; exact economy profile `E=(q,state_bits,clock_bits,input_bits,output_bits,transition_entries,program_bits)`; exact BFS/product extraction of sensors (input variation changes future outputs), actuators (state-controlled outputs), residual memory (`q_eventual > q_io_signature_classes`), environmental dependencies (invariance under background, single-port essentiality, minimum disrupting Hamming weight); natural-boundary criterion and identifiability limits.
- **Interventions (`OI-01`–`OI-12`):** per-step per-port `do/clamp/cut/freeze` mask semantics; exact sensor/actuator/memory/environment classification on Rule-184 `w1/w2/w3` frames and Rule-0/204 negative controls; 6144 cut-vs-clamp runs (0 mismatches), 84 do-vs-singleton-clamp policy checks, 28 constant-drive-vs-clamp checks; residual memory `w2` none, `w3` excess 1 bit; identifiability limit: all 27 one-input policies at horizon 3 cannot separate feedthrough vs hidden-tracker; equal economy profiles do not identify cybernetic capability (Rule-184 `w2,v1` particle and Rule-0 `w2,v1` inert control share `(q=4,state_bits=2,clock=0,input=2,output=2,entries=16,program=40)`).
- **Independent object replication (`ADV-01`–`ADV-16`):** fresh from-scratch implementation; 504 cross-check fields; 11 adversarial tests (mirror Rule 226 moves left, seed-shift covariance, etc.); Rule-184 discovery/transducers/sensors/alternatives/identifiability and object-theory moving-frame/extraction/natural-boundary collapse reproduced; cross-lane convention note: Rule-184 `w=2,v=1` reachable-from-`10` quotient `q=3` vs all-`2^w`-state quotient `q=4` (unreachable `00`), explicitly reconciled.

---

## 4. Scale, frames, effective geometry and natural boundaries

- **Frame transformations (`F1`–`F15`):** mirror involution `M(R)(l,c,h)=R(h,c,l)` splits 256 rules into 64 symmetric + 96 pairs; exact mirror covariance via state reversal/input swap/output swap; time-origin shift induces identity on the behavioral quotient under time-invariance (refuted without it: 2-state time-varying witness `q` 2->1); Galilean boost stencil span `3`, radius `|v|+1`; exact Rule 60 -> Rule 102 mirrored identity under `boost_{+1}`; boost does not preserve minimal state count (2560 minimizations over 256 rules, `w in {2,3}`, `v in {-2..2}`); finite boosted-region boundary formula; stacked `tau`-fold time blocking preserves quotient class count (2304 checks); coarse-boundary decimated observation can reduce it (46/512 reductions); spatial coarse-graining commutes with minimization iff `pi` is constant on every behavioral class (`F12`), with 494/4608 non-commuting cases (`F13`); observation-map monotonicity (512 checks).
- **Effective geometry (`C1`–`C11`):** structural influence cone from dependency offsets; exact affine observable cones via Frobenius (strict subset of structural cone); exact boundary/site influence sets (460 strict site losses, 0 subset failures); linear coarse-graining lumpability criterion `rowspace(PA) ⊆ rowspace(P)` (7312-subspace scan: 2016 lumpable, 248 descend, 1768 not, 128 reflecting, 48 commute); Frobenius decimation identities (80 rule-k checks, 1360 basis evaluations; ring operator `L^{2^k}=aS^{-2^k}+bI+cS^{2^k}`); block-metric distance distortion `<= b-1`; persistent sub-block equivalence only rules `{0,51,204,255}` at `w=4,5`.
- **Natural boundaries (`NB-01`–`NB-09`):** exact partition/interface cost objectives from minimal region transducers; compose→minimize exact on adjacent blocks (1456 checks, 0 failures; 1168 strict product compressions); **additive collapse**: under the declared combined additive objective the single block is optimal for 256/256 rules at `N=5,h=3` (and 0 nontrivial partitions strictly beat it, `OT-10`, `ADV-12`); but the choice of cost component changes the natural boundary (`NB-06/NB-07`; `program_bits` selects nontrivial partitions in 1275/3840 cases, `ADV-13`); degeneracies leave gauge freedom; greedy coarsening is non-confluent and terminates at non-global fixed points (Rule 90 `N=8,T=1`; `NB-08`).

---

## 5. Independent adversarial replication and specification audit

- **`renorm-adv` (`ADV-C1`–`ADV-C13`):** fresh code (no imports of target cores) replicated the rank theorem (extended grid up to `w` large/T=12, 2240 cases), `b`/`e` independence (384), behavioral quotient kernel equivalence (304), difference lemma across open/clamped/reflecting/ring/open-fixed-zero (21760 triples each), dyadic strict-compression criterion (1280 cases), submultiplicativity, temporal blocking rank invariance, H1–H4 classification; reproduced coordinator counts (1440/1280/860); refuted transfer to next-edge/left-edge/full-state outputs and clamped Dirichlet, confirmed ring/reflecting bounded support and the initial-set dependency. Verdict: **independently reproduced** with explicit qualifications.
- **`renorm-spec-adv` (`SADV-C1`–`SADV-C12`):** independent re-derivation and cross-lane audit. Verdict counts: 14 consistent, 15 needs qualification, 1 counterexample found (the `H-020` paraphrase). Cross-lane qualifications recorded: program-bit counts differ by declared table encoding (112 vs 160 for rule 90 `w=3,q=8`); `open` means fixed-zero in model lane but open-port in additive/coordinator/geometry lanes; `next_edge_pair` in additive (`C A^{1..T+1}`) vs `post_edges` in bench (`C A^{1..T}`, empty at `T=0`; witness Rule 90 `w=2,T=0`: q 4 vs 1); frame horizon `h` equals additive `T=h-1`; horizon-reachability qualification (Rule 51 `w=4` initial 0: unbounded reachable 2 vs horizon-0 reachable 1); all 115 numeric field comparisons match.
- **`object-adv` (`ADV-01`–`ADV-16`):** independent object replication and boundary comparison (see §3.4).
- **No Rule-110 target existed at object-adv dispatch time** (it ran before the Rule-110 lane merged; recorded as `ADV-16`); Rule-184/object-theory replication is complete, and Rule-110 analysis is supported by its own exact checks and tests.

---

## 6. Primary-source novelty audit (`sources/round9_findings.md`, `round9_sources.md`, `round9_claims.tsv`)

- **59 new bibliography entries** (49 direct full-text inspection, 5 abstract/metadata, 5 reported; 9 Round-8 entries reused); 48 claim rows `R9-C01`–`R9-C48`.
- **Prior art found for every ingredient:** exact CA coarse-graining/RG (`Israeli–Goldenfeld 2006` Eq. (1) commutation, repeated time blocking; `Edlund–Nilsson Jacobi 2010` PCA RG Eq. (5), fixed-point stability negative for Rules 60/90/102/150; `Song–Grochow 2020` backtracking algorithm; `Bulking I–II 2011` `alpha=<m,tau,T,s>` transforms and simulation quasi-orders); causal states / local causal states / particle machines explicitly for CA spacetime including Rules 54 and 110 (`Shalizi 2001` thesis Ch. 9–10, Def. 41 local causal states, Thm 18–20, Lemma 31, Thm 23, Defs. 43–46, ECA 54/110 examples; `Crutchfield–Hanson 1993` App. B minimal domain transducer; `Hordijk et al. 2001`; `McTague–Crutchfield 2006`; `Rupe–Crutchfield 2018/2018b/2020`, incl. Rule 60 lightcone asymmetry §IV.A.1); automatic glider/particle detection and catalogs (`Wuensche 1999`; `Shalizi et al. 2006`; `Seck-Tuoh-Mora et al. 2023`; `Cook 2004` Rule-110 catalog; `Martínez et al. 2007/2012/2014`; `Redeker 2010/2017`; `Evans et al. 1999`, `Awazu 1999`, `Fukś–Boccara 1998`, `Pivato 2005/2007` for Rule 184/54/110 particles); causal emergence (`Hoel et al. 2013/2016`; `Balduzzi 2011`; `Rosas et al. 2020`; `Barnett–Seth 2023`; `Varley 2020` ECA graph renormalization); standard observability rank (`Davis et al. 2009` Thm 3.4/3.5; Kalman 1960); automata minimality/product bounds (`Nerode 1958`; `Holzer–Rauch`).
- **Exact-phrase finding:** "computational renormalization group" is not an established prior term (search-based, `R9-C01`); CRG is a Round-9 umbrella term.
- **Novelty verdicts (`R9-C37`–`R9-C48`):**
  - Candidate A (additive finite-horizon observability-rank CRG formula): **partially novel at most** — direct specialization of standard observability rank + prior additive CA algebra; novel only as exact finite-horizon rule-class exponent table and CRG cost sequence.
  - Candidate B (compose→minimize compression vs product bound): **partially novel at most** — standard automata/quotient-product facts; exact CA block witnesses/CRG formulation likely new.
  - Candidate C (moving-region minimal boundary transducer for Rule 110/184 with sensors/actuators/memory/environment): **prior for object concept, catalogs, automatic detection**; at most partially novel for exact finite-horizon minimal boundary-transducer cost/certificate for a declared moving region.
  - Candidate D (natural-boundary cost criterion): **partially novel at most, high repackaging risk** (causal-state/EI/coarse-graining/Markov-blanket selection prior).
  - Candidate E (frame/coarse-graining non-invariance witnesses): **prior for non-invariance**; at most partially novel for explicit Galilean `x→x−vt` moving-frame cost witnesses (not found in classical CA sources; quantum Lorentz boosts and flexible-time slicings adjacent).
  - Broad novelty claims ("first automatic glider detection", "first causal-state machines on CA spacetime", "first CA coarse-graining", "first cross-scale causal emergence on ECA", "first Rule-110/184 catalogs") are **refuted** (`R9-C43`–`R9-C47`).
- **No exact prior found for:** the deterministic finite-horizon minimal boundary-transducer cost tuple; the explicit additive `min(w, alpha T+2)` table as a CRG cost sequence; compose→minimize strict-compression vs product witnesses for CA blocks; a zero-cost Galilean moving-frame theorem in classical CA; exact moving-region minimal transducer certificates for Rule 110/184 with sensor/actuator/memory extraction (search-based absence, not proof of absence).

---

## 7. Verification package and counts

- **Tests:** `1410 passed` (full integrated `pytest -q tests` at Round-9 checkpoint; includes 13 test files added by Round-9 lanes: 140 wave-1 + 77 wave-2 + 13 Rule-110 etc.).
- **Lean:** `lake build` succeeds for all targets including the new `Round9` target — **33 build jobs**; `proofs/lean/Round9.lean` is Mathlib-free, has **30 theorem declarations** (`behEq_refl`…`identifiability_negative`), verified by `tests/test_round9_lean.py` with no `sorryAx`.
- **Manifests:** `python3 tools/verify_manifests.py` verifies **142 Round-9 hashes** across 19 Round-9 manifests (all 18 experiment lanes + coordinator horizon) plus all prior-round manifests.
- **Claim ledger:** `claims.tsv` has **1750 rows** after merging all 20 Round-9 ledgers (288 Round-9 claims: 203 proved, 36 independently reproduced, 28 refuted, 11 conjectural, 10 numerically supported). Round-9 ledger prefixes `R9MODEL-`, `R9COMP-`, `R9ADD-`, `R9NL-`, `R9FRAME-`, `R9OBJTH-`, `R9OBJ110-`, `R9OBJ184-`, `R9SOURCE-`, `R9LEAN-`, `R9BENCH-`, `R9SPECADV-`, `R9HORIZON-`, `R9NATB-`, `R9SELF-`, `R9OBJ54-`, `R9INTERV-`, `R9GEOM-`, `R9ADV-`, `R9OBJADV-`.
- **Reproduce contract:** `bash tools/reproduce.sh --quick` (seed, full pytest, Lean build, manifest verification). The quick suite uses `tools/run_tests_parallel.py` (file-level parallelism; Lean checker files grouped sequentially to avoid `lake` races; `REPRO_JOBS` override), completing in ~31 s with 16 jobs instead of ~335 s single-process. `tools/reproduce.sh --full` now includes all 19 Round-9 lane reruns in dependency-ordered parallel waves; `tools/build_claims.py` merges Round-9 ledgers; `tools/verify_manifests.py` verifies Round-9 manifests (schema-tolerant).
- **Key claim IDs:** `ADD-C1`, `ADD-C2`, `ADD-C5`, `ADD-C6`, `ADD-C8`–`ADD-C12`, `H-001`, `H-004`, `H-006`–`H-021`, `RC-1`, `RC-4`–`RC-15`, `M01`–`M11`, `F1`–`F15`, `C1`–`C11`, `NB-01`–`NB-09`, `SS-C1`–`SS-C15`, `R9NL-01`–`R9NL-11`, `RB-01`–`RB-08`, `OT-01`–`OT-15`, `OI-01`–`OI-12`, `01`–`15` for Rule 184/110 (prefixes applied), Rule-54 claims `01`–`12`, `ADV-C1`–`ADV-C13`, `SADV-C1`–`SADV-C12`, `ADV-01`–`ADV-16`, `R9LEAN-001`–`R9LEAN-006`, `R9-C01`–`R9-C48`.

---

## 8. Worked example (additive CRG at dyadic scales, Rule 90)

Take Rule 90 (`a=1,b=0,c=1,e=0`, `alpha=2`), open block, all rows, current-edge output, horizon `T`. Theorem 1 gives `r(w,T)=min(w,2T+2)`.

- `T=1`: `r(w,1)=min(w,4)`: `w=1:1`, `w=2:2`, `w=4:4`, `w=8:4`, `w=16:4` — fixed-`T` state bits saturate at `beta=4` (H1), refuting linear growth in `w`.
- Compose 4+4 at `T=1`: local ranks `r(4,1)=4` each → product 8 bits (256 states); global `r(8,1)=4` (16 states); strict compression 4 bits (`beta=4<8`).
- Dyadic log schedule `T_k=k` (`w_k=2^k`): `r_k=min(2^k,2k+2)`: `k=1:2`, `k=2:4`, `k=3:8`, `k=4:10`, `k=5:12`, `k=6:14`, ... → state bits `Theta(k)` after `k>=4` (H2), state count `2^{2k+2}=4 w_k^2` (polynomial, not logarithmic).
- Dyadic linear schedule `T_k=w_k=2^k`: `r_k=w_k` for all `k`; `q_k=2^{w_k}`, table entries `4*2^{w_k}`, table program bits `4 w_k 2^{w_k}` (H3 in state bits, H4 in state count/table entries), state bits never exceed `w_k`.
- Frobenius/self-similarity: `A^{2^k}=L^{2^k}+R^{2^k}` on the infinite line/ring (SS-C1); on the open block `A_w^2=L_w^2+R_w^2+diag(1,0,...,0,1)` (boundary anomaly, SS-C4), so strong H5 is not claimed on open blocks.
- Rule 90 counterexamples: next-edge at `w=3,T=0` rank 1 vs 2; full-state at `w=4,T=0` rank 4 vs 2; clamped Dirichlet at `w=4,T=1` rank 2 vs 4; ring/periodic and reflecting agree on bounded scans only.

---

## 9. Most damaging counterexamples and preserved negatives

1. **Formula transfer is narrow:** next-edge/one-sided/full-state outputs, clamped Dirichlet boundary and fixed-background initial sets all have exact counterexamples (see §2.5); ring/reflecting agreement is bounded only. The additive theorem is not a theorem about arbitrary readout or absorbing conventions.
2. **Composition/structure limits:** trace-only finite-horizon time-slab minimization fails temporal cascade (Rule 170 `w=4,T1=T2=1`: q=8 vs handoff q=16, `RC-9`); product equality is false; dropping intra-block outputs loses rank (`H-006`); `H-020` paraphrase is false; cross-lane cost conventions diverge (program bits 112 vs 160; open fixed-zero vs open-port; post-update index), so claims must stay inside their declared convention (`SADV-C7`–`SADV-C9`).
3. **Nonlinear/regime limits:** nonlinear quotients are not powers of two (Rule 184 `q=3`; 37/240 rows), additive linear-part extrapolation fails in both directions (260 mismatches, `RB-04/05`), and horizon-3 quotients are not always stable (Rule 110 `w=6`: 59->63). No nonlinear all-scale rank law exists.
4. **H5/universality:** weak rank-profile recurrence is not operational self-similarity; strong H5 fails on open blocks and is partial on rings (`SS-C10`, `SS-C15`); Edlund–Nilsson Jacobi (prior) already showed deterministic self-similar CA RG fixed points are unstable under noise.
5. **Natural boundaries:** under the declared additive combined cost there is **no nontrivial natural boundary** in the tested scans (single block optimal 256/256); the answer changes with the declared cost component/weights (`OT-10`, `ADV-13`, `NB-06/07`), and greedy coarsening is non-confluent (`NB-08`). Natural-boundary claims are objective-dependent, not intrinsic.
6. **Object discovery caveats:** rigidity alone produces false positives (Rule-90 light-cone edges 48 raw/34 collapsed → localization filter 0); window width/anchor is partly bundling (`w=1` `1` vs `w=2` `10`; shifted anchors identical cost); Rule-110 worked example's reference 6-bit input interface has an unnecessary bit 0 and "fully functionally used" is refuted (claim 13); ether-frame velocity 10 boundary refuted (claim 14); bounded discovery is not an asymptotic Rule-110 glider classification (claim 15, conjectural); equal economy profiles do not imply sensors/actuators/memory/agency (`OI-08`, `OT-13/15`).
7. **Novelty:** broad claims of first-ever CA coarse-graining, causal-state machines, glider detection, ECA causal emergence, Rule-110/184 catalogs are refuted (`R9-C43`–`R9-C47`); the honest verdict is partially novel at most.
8. **Additive proof erratum:** Case 2 orientation phrase in `round9_renorm_additive/notes.md` was corrected during integration (`a=0,c=1` after reflection; upper-shift row action). No claim/result changed; manifest hash updated.

---

## 10. Other Round-9 lane outcomes (not selected as the frontier theorem)

- **`renorm-model` (`M01`–`M11`):** canonical Mealy interface, exact partition refinement validated against brute residual equivalence on tiny machines, `ca_block_transducer` for port/open/ring, exact gluing/cascade/coarse-graining/frame contracts, hypotheses H1–H5 measurement definitions, cost accounting; 0 failures across all cross-checks.
- **`renorm-compose` (`RC-1`–`RC-15`):** uniqueness of minimal realization (260 tiny machines, 33670 pairwise checks), timing convention sensitivity (Rule 170 w=1: current q=2 vs next q=1), width 1+1 = width 2 (all 256 rules), submultiplicativity, strict compression witnesses (Rule 90 4+4 T=1; Rule 110 width 8 full q=234 with hidden pair (22,26)), replacement invariance, trace-only slab refutation, closed-loop ring compressions (258/1024 strict), cost accounting (encoder table 1024 bits vs 8 raw state bits etc.), clock bits.
- **`renorm-nonlinear` (`R9NL-01`–`R9NL-11`):** 10-rule panel (22,30,45,54,110,126,184 + controls 60,90,150), widths 1..6, horizons 0..3; 761490 total checks, 0 failures; 37/240 non-power-of-two quotients; 9/60 blocks with `q_stable<2^w`; 4/60 horizon-3 unstable; stabilization preserves held-out length-4 replay (322560 checks); 600 split cases with 367 strict compressions; bounded regime witnesses and labeled conjectures (Rules 30/45 full-state conjecture; Rule 184 `q_stable<2^w` for `w>=4`).
- **`renorm-bench` (`RB-01`–`RB-08`):** 4602 cost-vector rows / 1208 configurations, 4444 refinement-vs-signature checks, 325472 replay state-word checks; affine formula agreement on 16 rules `w<=8,T<=6`; non-affine extrapolation refuted (260 mismatches); boundary-alphabet sensitivity; finite-horizon partitions not congruences until stabilization (Rule 170 w=3 T=1 post_edges q=2 vs stable 4).
- **`renorm-frame` (`F1`–`F15`):** see §4.
- **`renorm-geometry` (`C1`–`C11`):** see §4.
- **`renorm-natural-boundaries` (`NB-01`–`NB-09`):** see §4.
- **`renorm-selfsimilar` (`SS-C1`–`SS-C15`):** see §2.3.
- **`object-theory` (`OT-01`–`OT-15`), `object-intervention` (`OI-01`–`OI-12`)`, `object-adv` (`ADV-01`–`ADV-16`):** see §3.4.
- **`object-rule110` (`01`–`15`), `object-rule54` (`01`–`12`), `object-rule184` (`01`–`12`):** see §3.1–3.3.
- **`lean-renorm` (`R9LEAN-001`–`R9LEAN-006`):** 30 theorems covering behavioral equivalence, quotient realization, Myhill–Nerode lower bound, replacement invariance, product/cascade submultiplicativity, ceil-log2 subadditivity, time-shift horizon, time-blocking output stacking, identifiability negative; no `sorryAx`.
- **`source-audit` (`R9-C01`–`R9-C48`):** see §6.

---

## 11. Open map and next decisive experiment

**Open:**
- Strong operational H5: does the minimal quotient transition/output table (not just the rank profile) recur or converge under dyadic compose→minimize on rings/infinite line, and can it give a meaningful universality class for additive/nonlinear rules? (Currently only weak rank profile proved; strong H5 open blocks fail; ring partial.)
- All-scale ring/periodic and reflecting rank formulas (bounded scans match the open formula but no proof; ring wrap may create GF(2) path cancellations).
- Nonlinear ECA: no exact general rank law; bounded panel only. Candidate conjectures: Rules 30/45 `q_stable(w)=2^w`; Rule 184 `q_stable(w)<2^w` for `w>=4`.
- Natural boundaries: intrinsic criterion without declared cost weights; objective-dependence and non-confluence remain; additive combined cost collapses to no cuts on tested scans.
- Rule-110 asymptotic glider taxonomy: bounded discovery (6 species within caps) does not classify all Rule-110 gliders/Cook labels/universality; ether-frame and minimal-window claims are finite-horizon.
- Object/cybernetic identifiability: behavior alone cannot identify agency/internal mechanism; equal economy profiles collide across dynamics; cost tuple choices (table encodings, physical wiring) are declared, not hardware lower bounds.
- H5/universality literature prior (Edlund–Nilsson Jacobi 2010) suggests deterministic self-similar CA RG fixed points are fragile; reconcile with Round-9 Frobenius identities (which are linear-operator identities, not noise-stable RG fixed points).

**Next decisive experiment:** for the additive class, settle the **ring all-scale rank theorem** and **strong H5 table recurrence**: prove or refute exact cyclic-shift/operator decimation isomorphisms for dyadic `N=2^k m` rings across all 16 affine rules, including boundary/wrap anomalies; then extend the exact compose→minimize CRG to a non-additive rule family with a proved structural description (e.g. a particle/domain block transducer where the minimal quotient class count can be derived exactly, not just scanned).

---

## 12. Required closing fields

- **Strongest defensible answer:** a complete, independently replicated, source-audited **exact finite-horizon boundary-transducer CRG theorem for affine GF(2) radius-one ECA blocks** — quotient rank `r(w,T)=min(w,(a+c)T+2)`, `2^r` states, submultiplicativity and exact strict-compression criterion `beta<w`, and the dyadic H1–H4 regime table with cost units kept separate — together with **constructive moving-object discovery certificates** for Rule 184, Rule 54 and Rule 110 (exact moving-region boundary transducers, sensors/actuators/memory/environment, adversarial alternatives and negative controls). Strong H5 operational universality and nonlinear all-scale laws are explicitly not claimed.
- **Worked example:** Rule 90 (`alpha=2`), `r(w,T)=min(w,2T+2)`; fixed `T=1` saturates at 4 (H1); compose `4+4,T=1` compresses `8 -> 4` bits; log schedule `T_k=k` gives `r_k=min(2^k,2k+2)` (H2 state bits, polynomial state count); linear schedule gives `r_k=w_k` and `q_k=2^{w_k}` (H3 state bits / H4 state count); Frobenius `A^{2^k}=L^{2^k}+R^{2^k}` on line/ring vs boundary anomaly on open blocks.
- **Most damaging counterexample:** the additive formula fails outside its declared interface — exact witnesses for next-edge output (Rule 90 `w=3,T=0`: 1 vs 2), full-state output (Rule 90 `w=4,T=0`: 4 vs 2), clamped Dirichlet (Rule 90 `w=4,T=1`: 2 vs 4), fixed-background initial set (Rule 204 `w=4,T=0`: 1 vs 4) — plus trace-only time-slab minimization failing temporal cascade (Rule 170 `w=4,T1=T2=1`: q=8 vs 16), the natural-boundary collapse (single block optimal 256/256 under the declared additive combined cost), and Rule-110's refuted "fully used 6-bit interface" (input bit 0 has zero influence). These bound the positive claims sharply and are preserved as refutations.
- **Exact assumptions:** see `GOAL_SPEC.md` G4 and `ASSUMPTIONS.md` E1–E7: fixed binary radius-one ECA convention; affine/GF(2) linear part and constant; open-port ghost-cell boundary; current-edge output pair; all-rows initial set; horizon `y_0..y_T`; cost tuple separated (state/table/program/interface/clock/encoder); dyadic schedules `w_k=2^k`, `T_k=1,k,2^k`; subblocks minimized at the same horizon; full-output temporal blocking; moving-region exact causal interface, bounded declared caps; novelty discipline.
- **Open map:** strong operational H5/table recurrence; all-scale ring/reflecting proofs; nonlinear rank laws and Rule 110 asymptotic taxonomy; intrinsic natural-boundary criterion; identifiability/agency limits; physical wiring/encoder costs; Rule 150/105 and Round-8 open items preserved separately (`report_round8.md`).
- **Next decisive experiment:** prove/refute the all-scale ring rank theorem and strong H5 table recurrence for dyadic rings/infinite line across the 16 affine rules, then extend exact CRG to a non-additive family with a proved structural quotient formula.
- **Reproduce:** `bash tools/reproduce.sh --quick`; frontier checks via `python3 -m pytest -q tests/test_round9_*.py` and `python3 tools/verify_manifests.py`.
