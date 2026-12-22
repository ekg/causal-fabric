# Assumption census (living)

## Clock-free interaction theory (G1)

- A1 **Model finiteness:** regions and interface protocols are finite deterministic interactive transducers for exact theorems; infinite/asynchronous extensions require separate limits.
- A2 **Interface semantics:** blocking, quiescence, fairness and composition order are declared; untimed asynchronous traces may stutter only if the protocol permits.
- A3 **Clock accounting:** if a synchronous layered behavior is recovered, either phase is carried in region state or a clock/phase port is explicit; its label/program/interface cost is charged to a declared party.
- A4 **Observation/feedback:** observation maps and feedback fixed-point semantics are fixed; non-unique/ill-defined feedback is a counterexample boundary, not an implicit assumption.
- A5 **Cost unit:** persistent state bits/program/interface bits are declared separately; no physical energy or runtime exchange rate is assumed.

## Compressed CA prediction (G2)

- B1 **Rule encoding:** fixed radius-one ECA/block rule convention; rule-as-input is a separate problem.
- B2 **Input representation:** SLP/grammar size \(g\), exact production rules, binary \(N\), and cyclic/open boundary are declared; SLP size does not count expansion length \(N\).
- B3 **Time representation:** \(T\) in binary vs unary is explicit; unary results do not transfer silently to binary \(T\).
- B4 **Uniformity:** fixed-rule algorithms are uniform in \(g,N,T\); nonuniform per-rule bounds are labeled as such.
- B5 **SPACE/time and query model:** single cell vs full row, online query model, word-RAM vs bit model, and field are stated.
- B6 **Hardness:** reductions use named conjectures (P≠PSPACE etc.) and fixed-vs-input rules uniformly; failure of a search is not hardness.

## Ledger discipline

Any theorem/claim must name the assumptions it consumes. If an assumption is withdrawn or falsified, corresponding claims move to conditional/refuted and `COUNTEREXAMPLES.md` records the witness.


## Round-8 selected target-A lower bound (G3)

- D1 **Rule/field/radius:** fixed binary radius-one ECA, convention `f_R(l,c,h) = (R >> (4*l+2*c+h)) & 1`, GF(2); Rules 60/90/102 (affine complements 195/165/153). Rule 150/105 are explicitly excluded/open.
- D2 **SLP convention:** hash-consed binary-concatenation SLP over terminals `0,1`; `g` counts distinct reachable nodes including terminals; node lengths implicit in `O(log N)` bits; zero blocks `0^k` use `O(log k)` nodes; arbitrary noncanonical-dyadic SLPs are allowed. A unary-length or canonical-only encoding changes the theorem.
- D3 **Parameter/output encoding:** `T` and `i` in binary; single-cell bit output `x_T[i]`; deterministic exact bit/RAM cost measured in `g, log N, log T`. Whole-field output is not claimed.
- D4 **Boundary/cone:** dyadic ring, infinite zero-padded line, or open absorbing block where the entire backward cone lies in `[0,N-1]`; boundary changes are separate claims.
- D5 **Hardness hypothesis:** `P != parity-P` (`FP != #_2 P`); polynomial-time many-one reductions; no failed-search or support-size lower bound. Empty-clause/empty-formula and no-gate edge cases are repaired and total in the current implementation.
- D6 **Novelty discipline:** S1 search-based absence yields `partially_novel`, not a proof that no prior source exists; Frobenius/automaticity/SLP-query ingredients are prior art.

## Round-9 boundary-transducer CRG and object discovery (G4)

- E1 **Rule/field:** fixed binary radius-one ECA with convention `f_R(l,c,h)=(R>>(4l+2c+h))&1`; affine/GF(2) linear part `(a,b,c)` and constant `e`; `alpha=a+c` as ordinary integer in `{0,1,2}`. Nonlinear rules are separate (no GF(2) rank law).
- E2 **Boundary/interface/output:** open block width `w>=1`, external boundary stream `u=(u_L,u_R)` injected at ghost cells `x_{-1}=u_L`, `x_w=u_R`; current-edge output `y_t=(x_{t,0},x_{t,w-1})` (w=1 two ports tied to one cell). The model lane's `open` (fixed-zero ports, 0 input bits) differs from the additive/coordinator `open_port` (2 input bits); each claim names its boundary model. Ring (periodic), reflecting and clamped-Dirichlet boundaries are separate models with separate results.
- E3 **Initial set and horizon:** default all `2^w` GF(2) rows; fixed background/singleton is a separate restricted initial set (quotients can collapse; e.g. rule 204 w=4 T=0). Horizon `T` observes `y_0..y_T`; temporal blocking `tau` retains full block output words (dropping intra-block outputs can lower rank).
- E4 **Cost tuple:** quotient state count `q`, `state_bits=ceil log2 q`, input/output alphabet bits, transition/table entries, program bits under an explicitly declared encoding, interface bits/step, clock/phase bits (`0` for time-invariant static transducers; `ceil log2` phases charged separately when an explicit clock is supplied), encoder/table and wiring costs kept separate. Different lanes may declare different table encodings (e.g. 112 vs 160 program bits for rule 90 w=3 q=8); compare within one declared convention, never silently across.
- E5 **CRG schedule:** dyadic `w_k=2^k` with named schedules `T_k=1,k,2^k`; subblocks minimized at the same horizon before product-vs-global comparison; "product state bits" means the un-reminimized product of locally minimized quotients (re-minimization is the compression step).
- E6 **Object/discovery scope:** moving region `R_t=[a+vt,b+vt]×[t,t+τ)` over a declared background/ring/line, exact causal interface (backward cone minus window), bounded search caps declared; rigidity alone is not localization (Rule-90 false positives); port/window bundling and background-relative defect conventions are declared; no agency/function claim from economy profile alone.
- E7 **Novelty discipline:** source-audited prior art includes observability rank (Kalman/Davis), CA coarse-graining/RG (Israeli–Goldenfeld; Edlund–Nilsson Jacobi; Bulking), causal states/local causal states (Shalizi; Crutchfield; Rupe–Crutchfield), automatic glider detection/catalogs (Wuensche; Cook; Martínez; Pivato) and causal emergence (Hoel; Balduzzi; Varley). Round-9 novelty claims are limited to exact finite-horizon boundary-transducer cost/certificates and finite witnesses.
