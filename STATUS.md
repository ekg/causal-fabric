# Status — active goal mxyix18n-ylh23w

**Updated:** Round-9 frontier program integrated: additive boundary-transducer CRG rank/composition theorem, constructive object discovery (Rules 184, 54, 110), scale/frame/geometry/natural-boundary results, independent adversarial replication and primary-source novelty audit.

**Prior goals:** `mxyg3lem-z1tb6w` (Round 8) and `mxyekpyt-hmqc3n` (Round 7/7B) complete and independently audited.

## Selected frontier results

### 1. Additive finite-horizon boundary-transducer CRG theorem (`renorm-dynamics`)

- **Model:** fixed affine GF(2) radius-one ECA `f_R(l,c,h)=(R>>(4l+2c+h))&1`, block width `w>=1`, external boundary stream `u=(u_L,u_R)` at ghost cells `x_{-1}=u_L`, `x_w=u_R`, current-edge output `y_t=(x_{t,0},x_{t,w-1})` (w=1 ports coincide), all-rows initial set, horizon observations `y_0..y_T`.
- **Theorem 1 (proved):** the horizon-`T` behavioral quotient has exactly `2^{r(w,T)}` classes with `r(w,T)=min(w,(a+c)T+2)` (`alpha=a+c` integer in `{0,1,2}`; 16 affine rules split 4/8/4; `b` and `e` do not change rank). Complete row-span/induction proof + 1440 exact GF(2) rank checks + 480 Mealy partition checks, 0 failures.
- **Composition:** submultiplicativity `r(w1+w2,T) <= r(w1,T)+r(w2,T)`; strict compose→minimize compression iff `beta=(a+c)T+2 < w1+w2`; 2880 exact checks, 0 failures; exact witnesses.
- **Regimes (dyadic `w_k=2^k`, schedules `T_k in {1,k,2^k}`):** H1 constant (fixed `T`), H2 log state bits (`T_k=k`; state count polynomial in `w_k`), H3 boundary-proportional state bits (`T_k=w_k`), H4 rapid state count/table entries (`2^{Theta(w_k)}`; state bits remain linear `<= w_k`). H5 weak rank-profile recurrence proved; Frobenius identity `A^{2^k}=aL^{2^k}+bI+cR^{2^k}` proved/checked; strong operational H5 fails on open blocks (boundary anomaly/decimation loss) and is partial on rings; fully open.
- **Temporal blocking `tau`:** full-output blocking preserves quotient rank exactly; cost coordinates transform separately (state bits invariant; interface bits scale `tau`; table entries `q*4^tau`; explicit clock bits `ceil log2 tau` charged separately). Dropping intra-block outputs loses rank (exact witness Rule 102 `w=4,tau=2,L=4`: 4 vs 3).
- **Counterexamples/qualifications:** next-edge/one-sided/full-state outputs, clamped Dirichlet boundary, fixed-background initial sets, trace-only time-slab cascade; ring/reflecting boundaries bounded support only.

### 2. Constructive object discovery (`object-discovery`)

- **Rule 184:** single-car seed `{0}` gives row `{t}` at time `t` (proved by induction, checked `t=0..16`); moving region `w=2,v=1,anchor=0` has constant window word `10`, external input offsets `{w,w+1}`, minimal boundary transducer `q=3` (2 state bits), outputs window word; exact sensors/actuators/memory/environment; 710-candidate bounded scan returns exactly 10 moving records (all `v=1,p=1`); static/wrong-speed/width/anchor alternatives, interactions and negative/sign controls. Rigidity alone is insufficient (Rule-90 light-cone false positives) → explicit localization certificate.
- **Rule 54:** rule-derived periodic background cycles (5 found); on the canonical ring seed exactly one bounded nonempty defect trajectory `D_t={1+t,2+t}`; glider `W_t=[1+t,2+t]` with window period 2, input stream `10`, minimal boundary transducer `q=4` (2 state bits); sensors/actuators/memory/environment; alternatives and negative controls.
- **Rule 110:** rule-derived ether `00010011011111` (p=14, shift s=10, temporal period 7); bounded seed scan (1680 seeds) accepts 37 and finds 6 rigid moving species; selected minimal window `w=7`, lab velocity `2/3`, temporal period `q=3`, displacement `d=2` (`X_{t+3}=shift_2(X_t)`), minimum width 7 by exhaustive offset scan; moving rest-frame window keeps width 7 constant while lab frame needs 8–14; 128-state block transducer with exact Moore quotients; input bit 0 functionally unnecessary; 1643/1680 seeds rejected.
- **Object theory/intervention:** exact definitions (moving frame, economy profile, sensor/actuator/memory/environment extraction, natural boundaries, identifiability limits), positive/negative controls; boundary intervention semantics (do/clamp/cut/freeze) with exact witnesses; equal economy profiles do not identify cybernetic capability or agency.

### 3. Scale/frame/geometry/natural boundaries (`scale-geometry`)

- **Frame:** mirror involution splits 256 rules into 64 symmetric + 96 pairs; mirror covariance lemma; time-origin shift invariance under time-invariance (counterexample without); Galilean boost stencil span and Rule 60↔102 mirror witness; minimal state count not invariant under boost (2560-case scan); time-blocking rank invariance + cost transformation; coarse-graining commutes with minimization iff constant on behavioral classes (494/4608 counterexample cases).
- **Geometry:** structural vs exact observable cones; exact affine cones via Frobenius; linear coarse-graining lumpability criterion `ker P ⊆ ker(PA)`; 7312-case linear subspace scan.
- **Natural boundaries:** exact partition cost objectives; additive collapse (single block optimal 256/256 at N=5,h=3); objective/weight dependence, gauge degeneracy, non-confluent greedy coarsening.

### 4. Adversarial replication and novelty (`adversarial-novelty`)

- Independent fresh-code replication of the rank theorem, compression criterion, temporal blocking, H1–H4 (`renorm-adv` ADV-C1..C13); independent spec/convention audit (`renorm-spec-adv` SADV-C1..C12); object-discovery replication (`object-adv` ADV-01..ADV-16); intervention lane (`object-intervention` OI-01..OI-12).
- Source audit `sources/round9_findings.md`: 59 new entries (49 direct inspection); all core ingredients prior; novelty verdict `partially_novel` at most (`R9-C37`–`R9-C48`); broad "first introduced in Round 9" novelty claims refuted.
- Lean core `proofs/lean/Round9.lean` (30 theorems, Mathlib-free, no `sorryAx`), `Round9` Lake target builds (33 jobs).

## Verification checkpoint

- Integrated quick suite (after final merge): full pytest **1410 passed**, Lake **33 jobs**, all manifests verified (**142 Round-9 hashes** in addition to all prior-round manifests).
- `claims.tsv`: **1750** integrated claims (288 Round-9: 203 proved, 36 independently reproduced, 28 refuted, 11 conjectural, 10 numerically supported).
- Reports/certificates: `report_round9.md`; `experiments/round9_renorm_additive/` (Theorem 1), `experiments/round9_coord_horizon/`, `experiments/round9_renorm_horizon/`, `experiments/round9_renorm_selfsimilar/`, `experiments/round9_object_rule184/`, `experiments/round9_object_rule54/`, `experiments/round9_object_rule110/`.
- Reproduce contract: `bash tools/reproduce.sh --quick`.
- Repository checkpoint committed and pushed to `origin/main`; `git status` clean after the final commit.
