# Coordinator supporting certificate — additive finite-horizon block quotient

Status labels: proved (structural proof in this note; exact finite checks in `data/results.json`), conjectural/refuted only where stated.

## Model

Fixed radius-one ECA convention `f_R(l,c,h) = (R >> (4*l+2*c+h)) & 1`. For a width-`w` block with external left/right boundary inputs `u_t=(u_L,u_R)` and state `x_t∈GF(2)^w`, linear part `(a,b,c)` updates
`x_{t+1,i} = a x_{t,i-1} + b x_{t,i} + c x_{t,i+1}`, with `x_{t,-1}=u_L`, `x_{t,w}=u_R`. Output is the current boundary pair `y_t=(x_{t,0}, x_{t,w-1})` (for `w=1` both ports read the same bit). Equivalence over horizon `T` (observations `t=0..T`, all initial rows, all input words) is `x~x'` iff their difference is in `∩_{t=0}^T ker(C A^t)`. The quotient state count is `2^{r(w,T)}`, state bits `r(w,T)=rank(C,CA,...,CA^T)`. Affine constants cancel in state differences, so the quotient cardinality is unchanged for all 16 affine rules.

## Theorem (exact linear quotient rank)

- `a=c=0` (linear part constant/identity, Rules 0/204/255): `r=min(w,2)` for `w≥2`, and 1 for `w=1`, independent of `T`.
- Exactly one of `a,c=1` (one-sided Rules 60/102/170/240 and complements): `r(w,T)=min(w,T+2)`.
- `a=c=1` (two-sided Rules 90/150 and complements): `r(w,T)=min(w,2T+2)`.

**Proof.** For `a=c=0`, `A=bI`, so all rows `C A^t` stay in the span of the edge rows (rank ≤2; rank 2 for `w≥2` because the two edge rows are distinct, rank 1 for `w=1`). For one-sided rules, one edge row is fixed (or zero) under right multiplication by `A`, while the other edge row generates one new adjacent coordinate at each application of `A`; the union spans at most `1+(T+1)=T+2` coordinate directions and achieves `min(w,T+2)` (triangular/Jordan-chain induction). For two-sided `a=c=1`, induction on `t` shows the left-edge rows `e_0^T A^0,...,e_0^T A^t` span `e_0,...,e_t`; the right-edge rows span `e_{w-1-t},...,e_{w-1}`; their union has dimension `min(w,2T+2)` because the two intervals overlap only when they cover all `w` coordinates. Exact GF(2) rank verification over all 16 affine rules, `w=1..10`, `T=0..8`, gives 0 failures (`data/results.json`).

## Composition/minimization

Spatial gluing of two blocks of widths `w1,w2` yields a block of width `w1+w2`; quotient replacement is behavior-preserving on every boundary stream. If each subblock is minimized first, the product has state-bit upper bound `r(w1,T)+r(w2,T)`; minimizing the composite globally gives `r(w1+w2,T)`. Strict compression occurs whenever `r(w1,T)+r(w2,T)>r(w1+w2,T)` (e.g. one-sided/T=0 gives 2+2>2; two-sided large T small widths etc.; exact counts in results). This is an explicit iterated `compose -> minimize` renormalization transformation for additive blocks.

## Regimes (declared cost vector; no conflation)

With dyadic spatial block scale `w_k=2^k` and horizon scaling `T_k`:
- **H1 constant:** fixed `T`, `r_k=min(2^k,αT+2)` saturates at `αT+2`; state count/table entries also saturate.
- **H2 logarithmic:** for two-sided rules choose `T_k=Theta(log w_k)` (e.g. `T_k=(k-2)//2` gives `r_k=Θ(log w_k)`).
- **H3 boundary-proportional:** `T_k=Θ(w_k)` gives `r_k=Θ(w_k)` state bits linear in block width (boundary/time-slice scale).
- **H4 rapid:** with `T_k=Θ(w_k)`, state count `2^{r_k}=2^{Θ(w_k)}` and table entries `4·2^{r_k}` grow exponentially in scale; state bits grow linearly. (State bits themselves are at most `w`; do not conflate units.)
- **H5 universality/self-similarity:** additive rules split into asymptotic propagation classes `α∈{0,1,2}` (constant, one-sided, two-sided) with scale-invariant normalized profile `r(w,T)/w -> min(1, αT/w)`; exact dyadic Frobenius/operator recurrence is left to the self-similarity lane/audit.

## Scope/limitations

The theorem is for all initial rows, current-edge output pair, finite horizon observations `0..T`, GF(2), linear/additive rules; fixed background/reachable-subset, ring/open boundary gluing, next-edge output convention, nonlinear rules, and full asymptotic universality classes are separate. Bounded checks are not a substitute for the structural proof. Independent adversarial replication and source novelty audit are pending/recorded in Round-9 integration.
