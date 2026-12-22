# Round-9 additive CRG lane: exact GF(2) boundary-transducer quotient

Labels used below: **proved** (complete proof in this note), **independently reproduced** (separate exact computational route), **numerically supported** (bounded exact scan only, not an all-scale proof), **conjectural**, **refuted**.

## 0. Declared model (hypotheses named H1-H5 per `ROUND9_BRIEF.md`)

- Rule convention: `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`.
- Affine rule: `f(l,c,h) = e XOR a*l XOR b*c XOR c*h` over GF(2), linear part `(a,b,c)`, affine constant `e`. There are 16 affine ECA rules.
- Block width `w >= 1`; state `x_t in GF(2)^w`; external boundary stream `u_t = (u_L,u_R)`; ghost-cell boundary `x_{t,-1}=u_L`, `x_{t,w}=u_R`; update `x_{t+1,i} = a*x_{t,i-1} + b*x_{t,i} + c*x_{t,i+1} + e` (GF(2)).
- Default output convention **current-edge pair**: `y_t = (x_{t,0}, x_{t,w-1})`; for `w=1` both output ports read the same cell bit. Output port bits per step are declared as 2, effective distinct output bits `1` when `w=1`.
- Default boundary model **open port**: ghost cells carry the declared input stream. Default initial-state set: **all rows** `GF(2)^w`. Input words: all words of length `T` over the alphabet `{0,1}^2` (4 symbols).
- Horizon `T` observes `y_0,...,y_T`. Behavioral equivalence `~_T` on initial states: for every input word of length `T`, the output sequences `y_0,...,y_T` agree.
- Arithmetic: exact GF(2) matrices, integer ranks, integer state counts. No floating point.
- Cost vector is kept separate (Section 5): quotient state count `q`, state bits `ceil(log2 q)`, alphabet bits, interface bits/step, table entries/bits, clock bits, encoder/table costs.

## 1. Difference lemma and quotient cardinality

Let `A = A(a,b,c,w)` be the `w x w` GF(2) matrix with `A[i,i]=b`, `A[i,i-1]=a` for `i>=1`, `A[i,i+1]=c` for `i<=w-2` (open block). Let `C` be the output map: rows `e_0^T` and `e_{w-1}^T` (`w>=2`), or the single row `e_0^T` for `w=1`.

**Lemma 1 (input and affine-constant cancellation).** For two trajectories `x_t, x'_t` started from `x_0, x'_0` under the same input word `u_0,...,u_{T-1}`, the difference `d_t = x_t + x'_t` satisfies `d_{t+1} = A d_t` for all `t`, independent of `u` and `e`. Hence `y_t + y'_t = C d_t = C A^t d_0`.

*Proof.* Both trajectories satisfy `x_{t+1} = A x_t + B u_t + e*1` for the same boundary-input vector `B u_t` and constant vector `e*1`; adding the two GF(2) equations cancels `B u_t` and `e*1`, leaving `d_{t+1}=A d_t`. Linearity of `C` gives the output difference. QED.

**Corollary 1 (quotient cardinality).** `x ~_T x'` iff `C A^t (x+x') = 0` for all `t=0..T`. Thus equivalence classes are cosets of `K_T = intersection_{t=0}^T ker(C A^t)`, and the quotient has `2^{r(w,T)}` classes, where `r(w,T) = rank(C, C A, ..., C A^T) = dim span{e_0^T A^t, e_{w-1}^T A^t : 0<=t<=T}` (only `e_0` when `w=1`). In particular, the cardinality of the behavioral quotient is independent of the affine constant `e` and of the input-injection map, although the quotient transition table may depend on `b,e`.

*Proof.* Immediate from Lemma 1 and the rank-nullity theorem; cosets of a linear subspace partition GF(2)^w into `2^{dim quotient}` classes. QED.

**Corollary 2 (unbounded horizon / all finite input words).** If equivalence is required for all finite input words of every length (horizon `T -> infinity`), the quotient rank is `r_infinity(w) = 1` for `w=1`, `min(w,2)` for `a=c=0`, and `w` for any rule with `a+c>0`. The quotient transition is a finite Mealy/Moore quotient obtained by partition refinement that stabilizes after at most `2^w` refinements; horizon-`T` refinement agrees with `~_T` by induction on `T` because the difference of successors under any input is `A(x+x')`.

*Proof.* Take `T` large in Theorem 1: for `alpha=0` the rank is already constant `min(w,2)` (and `1` for `w=1`); for `alpha=1` the rank equals `w` once `T >= w-2`; for `alpha=2` it equals `w` once `2T+2 >= w`. The partition-refinement equivalence is `~_T` by induction (initial partition by current output, and one refinement adds one input step and checks all 4 input symbols). QED.

## 2. Exact rank theorem (proved)

**Theorem 1 (exact additive finite-horizon quotient rank).** For every affine ECA rule with linear part `(a,b,c)`, every width `w>=1` and horizon `T>=0`, with integer coupling count `alpha = a + c in {0,1,2}` (ordinary integer sum, not GF(2) sum),

`r(w,T) = min(w, alpha*T + 2)`.

Equivalently, piecewise by linear-part class:
- `a=c=0`: `r(w,T)=min(w,2)` for `w>=2`, and `r(1,T)=1`;
- exactly one of `a,c` is `1`: `r(w,T)=min(w,T+2)` for `w>=2`, and `r(1,T)=1`;
- `a=c=1`: `r(w,T)=min(w,2T+2)` for `w>=2`, and `r(1,T)=1`.

Consequently the horizon-`T` behavioral quotient has exactly `2^{r(w,T)}` states for every affine rule (the affine constant `e` is irrelevant to the count).

### Proof

First handle `w=1` separately. Then `A=[b]` (the two ghost cells are boundary inputs, not state coordinates), and the two edge output ports coincide, so `C=[e_0^T]`. The row `e_0^T A^t = b^t e_0^T`; the `t=0` row is `e_0^T`, so the span has dimension 1 for every `T>=0` and every class. This equals `min(1, alpha*T+2)=1`, and also the stated `r(1,T)=1`.

Now let `w>=2`. Write `e_i^T` for the standard row vectors.

**Case 1: `a=c=0` (`alpha=0`).** Then `A=bI_w`. Hence `e_0^T A^t = b^t e_0^T` and `e_{w-1}^T A^t = b^t e_{w-1}^T`. Every row lies in `span{e_0^T, e_{w-1}^T}`; at `t=0` both `e_0^T` and `e_{w-1}^T` occur and are linearly independent because `w>=2`. Thus `r(w,T)=2=min(w,2)` for all `T>=0`.

**Case 2: exactly one of `a,c` is 1 (`alpha=1`).** Reflection symmetry `i -> w-1-i` exchanges `a` and `c` and preserves the two-edge output pair, so assume without loss of generality `a=0, c=1`. Let `D` be the upper shift matrix with `D_{i,i+1}=1` for `i<=w-2` and zero elsewhere. Then `A=bI+D`, with `D` nilpotent and commuting with `I`, and row-vector action `e_k^T D = e_{k+1}^T` for `k<=w-2`, `e_{w-1}^T D = 0`. (Integration erratum: an earlier phrasing of this line said `a=1,c=0`; the row-span argument is identical up to reflection with the two edges exchanged. The mirror case `a=1,c=0` is obtained by `i -> w-1-i`.) Over GF(2),

`e_0^T A^t = e_0^T (bI+D)^t = sum_{j=0}^{min(t,w-1)} binom(t,j) b^{t-j} e_j^T`.

For `t <= w-1`, the coefficient of `e_t^T` is `binom(t,t) b^0 = 1`, and the support is contained in `{e_0^T,...,e_t^T}`. Hence the rows `e_0^T A^t`, `t=0..min(T,w-1)`, form a triangular system of rank `min(T,w-1)+1` spanning `span{e_0^T,...,e_min(T,w-1)^T}`. From the right edge, `e_{w-1}^T A^t = b^t e_{w-1}^T` because `e_{w-1}^T D=0`; `t=0` contributes `e_{w-1}^T`. If `T <= w-2`, `e_{w-1}^T` is outside `span{e_0^T,...,e_T^T}`, giving dimension `(T+1)+1=T+2`; if `T >= w-1`, `e_0^T A^t` for `t=0..w-1` already spans all `w` coordinates, giving dimension `w`. Therefore `r(w,T)=min(w,T+2)`.

**Case 3: `a=c=1` (`alpha=2`).** With the open block, `A=bI+L+U` where `L` is the lower shift (`a` term) and `U` the upper shift (`c` term). Consider the left-edge rows `e_0^T A^t`. By induction on `t <= w-1`, the support is contained in `{e_0^T,...,e_t^T}`: row `e_0^T A` has coefficients only at columns 0 and 1, and multiplying a vector supported in `0..t` by `A` can only reach columns `-1..t+1`; column `-1` is absent in the open block, so support stays in `0..t+1`. The coefficient of `e_t^T` in `e_0^T A^t` equals the parity of walks of length `t` from coordinate 0 to coordinate `t` in the open path graph with self-loops (`b`) and allowed moves `-1/+1`; net displacement `t` in exactly `t` steps forces every step to move `+1`, so the `+1`-step path `0->1->...->t` is the unique walk and its weight is `1`. Hence the rows `e_0^T A^t`, `t=0..min(T,w-1)`, are triangular in coordinates `0..min(T,w-1)` with diagonal entry 1 and span `span{e_0^T,...,e_min(T,w-1)^T}`. Symmetrically, the right-edge rows `e_{w-1}^T A^t` have support in `{e_{max(0,w-1-t)}^T,...,e_{w-1}^T}`, coefficient 1 on the leftmost coordinate `e_{w-1-t}^T`, and span that right interval. For `T>=w-1` both sides span all of GF(2)^w, so `r=w`. For `T<=w-1`, the left interval is `[0,T]` and the right interval is `[w-1-T,w-1]`, each of size `T+1`; their union is all `w` coordinates when `2(T+1)>=w`, and otherwise has size `2(T+1)`. Thus `r(w,T)=min(w,2(T+1))=min(w,2T+2)`.

**Unified corollary.** Since `alpha=0,1,2` for the three cases, the three piecewise formulas are identically `min(w, alpha*T+2)` for every `w>=1,T>=0` (including the separately proved `w=1` value `1`). QED.

**Rule partition (16 affine rules).** `independent_cells` (`a=c=0`, 4 rules): `{0,51,204,255}`. `one_sided` (exactly one of `a,c` is 1, 8 rules): `{15,60,85,102,153,170,195,240}`. `two_sided` (`a=c=1`, 4 rules): `{90,105,150,165}`.

### Exact finite checks (supporting only)

- `data/results.json` `theorem_checks`: exact GF(2) matrix ranks vs Theorem 1 for all 16 affine rules, `w=1..10`, `T=0..8`: **1440 checks, 0 failures** (first independent computational route).
- `mealy_checks`: explicit finite Mealy/Moore transducer on all `2^w` rows, partition refinement by outputs and all 4 input symbols, for `w=1..6`, `T=0..4`, all 16 affine rules: **480 checks, 0 failures**; infinite-horizon stabilization for `w=1..6`: **96 checks, 0 failures** against `2^{r_infinity}` with `r_infinity=1` for `w=1`, `min(w,2)` for `a=c=0`, and `w` otherwise (second independent computational route).
- These bounded checks validate the declarations and catch implementation errors; the induction/row-span proofs above are the all-scale proof.

## 3. Sensitivity to output convention, boundary model, and initial-state set

General observation (**proved**): by Lemma 1, the quotient cardinality depends on the model only through the pair `(C,A)` of the linearized difference dynamics. Changing the input-injection map or the affine constant leaves the rank unchanged; changing the output map `C` or the difference operator `A` can change it.

### 3.1 Output conventions (exact counterexamples to Theorem 1)

All scans below cover all 16 affine rules, `w=1..6`, `T=0..4` (480 checks per convention).

- **Next-edge pair** `y_t=(x_{t+1,0},x_{t+1,w-1})` (observations `C A^{t+1} d_0` for `t=0..T`): **224 mismatches**. Exact witness: rule 90 (`a=1,b=0,c=1,e=0`), `w=3`, `T=0`: declared formula `min(3,2)=2`, actual rank `rank(C A)=1` because `e_0^T A = e_1^T` and `e_2^T A = e_1^T`. Also rule 0, `w=2,T=0`: declared `2`, actual `0` (A=0). Explanation: shifting the observation window to `t=1..T+1` drops the `t=0` state readout; for `A=0` no state affects next-edge output.
- **One-sided output** `y_t=x_{t,0}` only: **320 mismatches**. Exact witness: rule 102 (`a=0,b=1,c=1`), `w=2`, `T=0`: declared `2`, actual `rank(C)=rank([e_0^T])=1`. In general one output port cannot distinguish two independent edge bits at `T=0` for `w>=2`.
- **Full-state output** `y_t=x_t`: **184 mismatches**. Exact witness: rule 90, `w=4`, `T=0`: declared `min(4,2)=2`, actual `rank(I_4)=4`. Reading the whole row makes all `w` coordinates observable at `t=0`, independent of `T`.

### 3.2 Boundary models

- **Open with fixed-zero exterior (no external input stream)**: `A` equals the open-block `A`, so by Lemma 1 the horizon-`T` quotient cardinality is identical to the declared formula. Scan `w=1..6,T=0..4`: **480 checks, 0 mismatches** (**proved** unchanged; scan is support). Only the input alphabet changes (1 symbol instead of 4).
- **Ring/periodic boundary** (`x_{t,-1}=x_{t,w-1}`, `x_{t,w}=x_{t,0}`, wrap coupling in `A`): all 16 affine rules scanned for `w=1..16`, `T=0..10`: **2816 checks, 0 mismatches** with Theorem 1. Status: **numerically supported (bounded scan only), no counterexample found**; we do not claim an all-scale proof here. Interface cost differs from open: no external boundary input alphabet (`input_ports_bits_per_step=0`), output ports still 2 (1 effective bit at `w=1`), and periodic wrap wiring cost is not charged in the quotient rank (must be charged separately in a physical/causal model).
- **Reflecting boundary** (`x_{t,-1}=x_{t,0}`, `x_{t,w}=x_{t,w-1}`): scanned `w=1..8`, `T=0..6`, all 16 affine rules: **896 checks, 0 mismatches**. Status: **numerically supported (bounded scan only)**.
- **Clamped Dirichlet boundary** (open update followed by pinning the two boundary state coordinates to zero): **192 mismatches** over `w=1..6,T=0..4`. Exact witness: rule 90, `w=4`, `T=1`: declared formula `min(4,4)=4`, actual rank `2`. Reason: clamping zeroes rows 0 and `w-1` of the difference operator, so after `t=0` the boundary output rows `C A^t` vanish; only the `t=0` edge rows (`rank 2`) remain. This refutes transferring Theorem 1 to a clamped-interior boundary model.

### 3.3 Initial-state set

Theorem 1 is for the **all-rows** initial set. With a fixed background initial row, quotient state counts can collapse: rule 204 (`a=0,b=1,c=0,e=0`), `w=4,T=0`, starting from initial row `0`, has **1 reachable state** under all input words (because `a=c=0`, boundary streams do not couple; `x'=x`), whereas the all-rows horizon-0 quotient has `2^r=4` classes (`r=2`). Exact witness in `data/results.json`; this is a **refutation** of applying the formula to single-background initial sets, not of Theorem 1.

## 4. Spatial composition, minimization, and dyadic CRG

**Lemma 2 (submultiplicativity, proved).** Gluing blocks of widths `w1,w2` yields a block of width `w1+w2`; replacing each subblock by its horizon-`T` behavioral quotient preserves every external boundary-stream behavior, and the product realization uses at most `r(w1,T)+r(w2,T)` persistent bits. Hence `r(w1+w2,T) <= r(w1,T)+r(w2,T)` and `q(w1+w2,T) <= q(w1,T)*q(w2,T)`. Directly from Theorem 1 this is also the elementary inequality `min(w1+w2,c) <= min(w1,c)+min(w2,c)` with `c=alpha*T+2` (for `alpha=0,w=1` the `min(w,2)` formula already fits the same form).

*Proof.* Run the two minimal quotient transducers in parallel, wiring the shared internal boundary stream between them. The pair state has `r1+r2` bits and reproduces the composite's external output for every external input word; the minimal behavioral quotient of the composite is a quotient of this product realization (Corollary 1). QED.

Exact scan: all 16 affine rules, `w1,w2 in {1,2,3,4,6,8}`, `T in {0,1,2,4,8}`: **2880 checks, 0 failures** of submultiplicativity.

**Iterated dyadic compose->minimize.** For `w_k=2^k`, split into two equal half-blocks of width `w_k/2`, minimize each locally at horizon `T` (state bits `r(w_k/2,T)` each), and compare the product `2*r(w_k/2,T)` with the globally minimized composite `r(w_k,T)`. Strict compression occurs exactly when `2*r(w_k/2,T) > r(w_k,T)`.

Exact strict-compression witnesses (from `data/results.json`, all exact ranks):
- `independent_cells` (rule 204, `a=0,b=1,c=0`), `T=1`, `w=4`, split `2+2`: local ranks `[2,2]`, product bits `4`, global bits `2`, **compression 2 bits** (`w=2` split `1+1` gives equality `2=2`).
- `one_sided` (rule 102, `a=0,b=1,c=1`), `T=2`, `w=8`, split `4+4`: local ranks `[4,4]`, product bits `8`, global bits `4`, **compression 4 bits**.
- `two_sided` (rule 90, `a=1,b=0,c=1`), `T=1`, `w=8`, split `4+4`: local ranks `[4,4]`, product bits `8`, global bits `4`, **compression 4 bits**.

Equality (no strict compression) witnesses: rule 204 `T=0,w=2,split 1+1` (`2=2`); rule 102 `T=0,w=2,split 1+1` (`2=2`); rule 90 `T=1,w=4,split 2+2` (`4=4`). The dyadic tables for representatives rule 204/102/90 at `T=0,1,2`, `k=1..6`, are in `data/results.json` (`renormalization.dyadic_tables`), with exact ranks and naive unit-product bits `w*r(1,T)=w`.

Under fixed `T`, the exact renormalization flow for the quotient state bits at each doubling is `r_k = min(2^k, alpha*T+2)`: once `w_k >= alpha*T+2`, the rank saturates at `alpha*T+2` and the globally minimized composite stops growing, while the product of locally minimized half-blocks keeps doubling its excess (`2*(alpha*T+2)`) and the naive unit product grows as `2^k`. This is an explicit iterated `compose -> minimize` renormalization that removes width-linear state growth for fixed horizon.

## 5. Hypotheses H1-H5 with declared horizon schedules and separate cost units

Declared schedules with `w_k=2^k`:
- **constant**: `T_k = 1` (results also note `T_k=0` behaves the same for rank saturation);
- **log**: `T_k = k` (since `k = log2 w_k`);
- **linear/boundary-proportional**: `T_k = 2^k = w_k`.

Cost units (kept separate in `cost_vector` and in every regime row):
- `quotient_state_bits = r(w,T)`, `quotient_state_count = 2^r`;
- `transition_table_entries = 4*q` for open port alphabet (1 symbol for ring/no-input), `transition_table_bits_declared = 4*q*max(1,r)` for one declared encoding;
- `output_table_entries = q`, `output_table_bits_declared = q*effective_output_bits`;
- `interface_port_bits_per_step = 2 input + 2 output = 4` for open (ring: `0+2=2`; `w=1` effective output bit is 1 but declared ports are 2);
- `clock_bits = 0` for the fixed-rule static transducer; if a scale index or rule-selection program is stored, its `ceil(log2 K)` bits and encoder/table cost are separate and not charged to `q`.

Using Theorem 1 (`r_k = min(2^k, alpha*T_k+2)`):

| class | schedule | state bits `r_k` | state count `q_k=2^{r_k}` | table entries `4q_k` | H-label by unit |
|---|---|---|---|---|---|
| `independent_cells` (`alpha=0`, 4 rules) | constant `T_k=1` | `min(2^k,2)` | `4` for `k>=1` | `16` for `k>=1` | **H1** in all units |
| | log `T_k=k` | `min(2^k,2)` | `4` for `k>=1` | `16` | **H1** in all units (T cannot grow rank) |
| | linear `T_k=2^k` | `min(2^k,2)` | `4` for `k>=1` | `16` | **H1** in all units |
| `one_sided` (`alpha=1`, 8 rules) | constant `T_k=1` | `min(2^k,3)` | `8` for `k>=2` | `32` | **H1** in all units |
| | log `T_k=k` | `min(2^k,k+2)=k+2` (`k>=2`) | `2^{k+2}=4w_k` | `16w_k` | **H2** in state bits; state count/table polynomial in `w_k` |
| | linear `T_k=2^k` | `2^k=w_k` | `2^{w_k}` | `4*2^{w_k}` | **H3** in state bits; **H4** in state count and table entries |
| `two_sided` (`alpha=2`, 4 rules) | constant `T_k=1` | `min(2^k,4)` | `16` for `k>=2` | `64` | **H1** in all units |
| | log `T_k=k` | `min(2^k,2k+2)=2k+2` (`k>=3`) | `2^{2k+2}=4w_k^2` | `16w_k^2` | **H2** in state bits; state count/table polynomial in `w_k` |
| | linear `T_k=2^k` | `2^k=w_k` | `2^{w_k}` | `4*2^{w_k}` | **H3** in state bits; **H4** in state count and table entries |

Notes on H labels (preserving units):
- **H1** (constant normalized minimal state/cost): holds for all `alpha=0` schedules, and for `alpha=1,2` at constant horizon `T_k=1` (state bits, state count, and table entries all constant after `w_k` exceeds `alpha*T+2`).
- **H2** (logarithmic state growth): holds in **state bits** on `T_k = Theta(log w_k)` for `alpha=1,2`; the **state count** then grows polynomially in `w_k` (`Theta(w_k)` for `alpha=1`, `Theta(w_k^2)` for `alpha=2`), not logarithmically; do not conflate.
- **H3** (state proportional to boundary size): holds in **state bits** on `T_k = Theta(w_k)` for `alpha=1,2`; state bits are always at most `w_k`, so state bits never grow exponentially.
- **H4** (rapid/full-state minimal realization): holds in **state count** and **table entries** on `T_k = Theta(w_k)` for `alpha=1,2` (`q=2^{w_k}`, nearly full-state); it is false if misread as exponential growth of state bits. For `alpha=0` it does not hold in any unit.

**H5 candidate (limited, no overclaim).** The proved rank formula gives the exact scale-invariant normalized profile `r(w,T)/w = min(1, (alpha*T+2)/w) -> min(1, alpha*rho)` for `w -> infinity` with `T = rho*w`, `rho>=0`, so additive affine rules split into three propagation classes `alpha=a+c in {0,1,2}` with limiting profiles `0`, `min(1,rho)`, `min(1,2rho)`. This is a **proved corollary** for the rank profile. Interpreting it as full effective-dynamics/self-similarity recurrence is at most **conjectural**: the quotient transition/output table depends on `b,e` and boundary encoding, and we have not shown scale-isomorphic quotient dynamics; no universality claim beyond this additive GF(2) interface/model is made.

## 6. Scope, negative results, and open risks

- **Proved** here: Theorem 1 (all-scale exact rank for all 16 affine rules, all `w>=1,T>=0`), Corollary 1 (quotient cardinality `2^r`, independence of `e`), Lemma 2 (submultiplicativity), open-fixed-zero boundary invariance, and the H1-H4 classification in the declared schedules.
- **Numerically supported only (bounded exact scans):** ring/periodic boundary equality (`w<=16,T<=10`, 2816 checks, 0 mismatches) and reflecting boundary equality (`w<=8,T<=6`, 896 checks, 0 mismatches); no general proof claimed for these alternative operators.
- **Refuted outside declared hypotheses / exact counterexamples:** next-edge output (rule 90, `w=3,T=0`: 1 vs 2), one-sided output (rule 102, `w=2,T=0`: 1 vs 2), full-state output (rule 90, `w=4,T=0`: 4 vs 2), clamped Dirichlet boundary (rule 90, `w=4,T=1`: 2 vs 4), and single-background initial set (rule 204, `w=4,T=0`: 1 reachable state vs `q=4` all-rows).
- **Not covered:** nonlinear ECA rules (separate lane), tensor/complex-amplitude quotients, causal/physical wiring cost for ring closure or block gluing, minimal program/description bits beyond the declared table encoding, prior-source novelty audit, independent adversarial replication.
- **Open risk:** ring/reflecting coincidence could be a finite-range accident; do not cite as proved. The H2/H3 asymptotic claims rely on the declared horizon schedules; changing schedule slope changes constants (e.g. two-sided saturation threshold is `2T+2`, so `T_k=Theta(w_k)` with any positive constant still gives `Theta(w_k)` state bits, but threshold constants differ). Cost tuple entries are one declared encoding, not a proven hardware lower bound.

## 7. Reproduction

```
python3 -m experiments.round9_renorm_additive.run_all
python3 -m pytest tests/test_round9_renorm_additive.py -q
```

`manifest.json` records `results_file="data/results.json"`, its SHA-256, and repo-relative SHA-256 hashes of `core.py`, `run_all.py`, `notes.md`, `claims.tsv`, and the test file. All computations are deterministic exact GF(2)/integer; there is no sampling, wall-clock, or floating-point input.
