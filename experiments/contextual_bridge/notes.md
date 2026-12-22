# Lane 9 — cross-model bridge and linear-systems characterization

Scope: compare the finite-state contextual quotient, linear observability and
reachability, the contextual Hankel operator, and the static tensor contextual
rank `r(T | U, W)`.  All computational evidence is exact GF(2), integer, or
exact rational rank (`fractions.Fraction`); no floating point or SVD is used.
Theorems are stated over a field `F` where useful and instantiated over GF(2)
for all examples.

Files owned by this lane:

- `experiments/contextual_bridge/linear_bridge.py` — linear-system contextual
  rank profile, contextual Hankel matrix, exact finite Moore-machine backward
  quotient, ordinary observability/reachability comparison.
- `experiments/contextual_bridge/tensor_bridge.py` — static tensor contextual
  rank, exact rational flattening matrices, unconstrained replacement lift,
  exhaustive small replacement check, product/local and CP-rank obstructions,
  trajectory-map bridge and delay-chain separation.
- `experiments/contextual_bridge/counterexamples.py` — nonlinear-output,
  Rule 110 CA, non-subspace input, and feedback contexts.
- `experiments/contextual_bridge/fixtures.py` — candidate shared Round-3
  fixtures (finite-state quotient and linear/tensor contextual rank).
- `experiments/contextual_bridge/run_experiments.py` — deterministic driver
  writing `results.json`.
- `experiments/contextual_bridge/results.json` — generated summary.
- `experiments/contextual_bridge/claims.tsv` — lane claim ledger.
- `tests/test_contextual_bridge.py` — exact test suite.

Run from repository root:

```bash
python3 experiments/contextual_bridge/run_experiments.py
python3 -m pytest -q tests/test_contextual_bridge.py
```

Resource log: CPU-only Python 3 standard library plus existing lane 7/6 helper
modules; full driver run is <0.2 s and the 26-test suite is <0.3 s on the
development machine.  `results.json` is deterministic (no seed, no random
scan).  SHA-256 of `results.json` at this round:
`06c3bc977887ba6d39cb26be6827786d71d575c9f67eff26911ef6134d78de7a`.

---

## 1. Definitions

### 1.1 Linear finite-horizon system and interface

Fix a field `F` (all computations below use `F = GF(2)`).  A finite-horizon
linear deterministic system is

\[
  x_{t+1} = A x_t + B u_t,\qquad y_t = C x_t,\qquad t=0,\dots,T,
\]

with:

- state space `X = F^n`, `A in F^{n x n}`, `B: U -> X` with allowed per-step
  input subspace `U <= F^p`, `C: X -> F^m`;
- initial set `X_0` a linear subspace of `F^n` (an affine offset
  `x_0^off + X_0` changes only the constant part of the behaviour, not the
  residual difference ranks); implementation default is `X_0 = F^n`, and
  `X_0 = {0}` is represented by the empty basis;
- allowed input trajectories are the product `U_T = U^T` (a general trajectory
  subspace `U_seq <= (F^p)^T` works in the definitions and proofs by replacing
  the control projection `R_t^{ctrl}` with the projection of `U_seq` to state
  coordinates at time `t`; the implementation uses product `U^T`);
- observed output quotient `W`: a linear map from the output trajectory space
  `\bigoplus_{t=0}^T F^m` to an observed space.  The implementation covers
  per-time output quotient rows `w_i` applied to `C x_t` and a subset
  `observed_times subset {0,...,T}`; the general formulas below allow an
  arbitrary linear `W` on the trajectory space.

The output trajectory map is linear in `(x_0, u_0,\dots,u_{T-1})`:

\[
  (x_0,u) \longmapsto W\,(C x_0,\; C x_1,\;\dots,\; C x_T).
\]

We write `H_k` for the stacked observability rows over offsets `0..k`:

\[
  H_k = \begin{bmatrix} C \\ CA \\ \vdots \\ CA^k \end{bmatrix},
  \qquad
  W_{\ge t} H_{T-t}
\]

for the rows of `W` restricted to observed times `t..T` composed with state at
layer `t` (for a per-time block-diagonal `W`, these are the rows `w C A^r`,
`r=0..T-t`).  Define the reachable difference subspace at layer `t`:

\[
  R_t = A^t X_0 + \operatorname{span}\{A^{t-1-j} B u : 0\le j < t,\; u\in U\}.
\]

The initial offset contributes a constant and is omitted from difference
spaces.

### 1.2 Finite-horizon contextual quotient (cost unit: state count / persistent bits)

At layer `t`, a reachable state has a **residual function** mapping every
allowed continuation input sequence `(u_t,\dots,u_{T-1}) \in U^{T-t}` to the
observed output sequence at times `t..T`.  Two states are contextually
equivalent at layer `t`, written `x ~_t x'`, iff their residual functions agree
for every allowed continuation.

The finite-state contextual quotient is the partition into these classes.  Its
cost units, following the lane-1/transducer convention:

- `#classes_t` = state count at layer `t`;
- with free clock/layer transitions, persistent bits =
  `ceil(log2(max_t #classes_t))`.  Transition storage, lookup runtime, and
  interface maps are counted separately and are not part of this rank theorem.

This is the definition used when we later ask whether a quotient of `R` or an
arbitrary exact replacement `R'` is optimal.

### 1.3 Static tensor contextual rank

For a linear map `M: F_2^p -> F_2^q` and subspaces `U <= F_2^p`,
`W` an output quotient (row map on `F_2^q`), the candidate static contextual
rank is

\[
  r(M\mid U,W) \;=\; \operatorname{rank}(W M|_U).
\]

The graph tensor of `M` is the unnormalised equal superposition on
`C_M = {(z, Mz) : z in F_2^p}`.  Restricting the input legs to `U` and applying
`W` on output gives the graph tensor of `W M|_U`.  Its flattening matrix across
input-versus-output legs has rows indexed by `z in U` and one `1` per row in
the column of the observed value `W M z`.  This is the static tensor quantity
we relate to the dynamical ranks below; it is not a causal memory by default.

---

## 2. Main theorems and proofs

### Theorem 1 (Linear contextual quotient = rank of contextual observability operator)

Assume the linear model of §1.1 over a field `F` of cardinality `q` (for
GF(2), `q=2`), with product input subspace `U^T`, and `N_t = ker(W_{\ge t} H_{T-t})`.
Then:

1. For `x,x' in R_t`,
   \[
     x \sim_t x' \iff x-x' \in N_t.
   \]
   Equivalence classes are the cosets of the subspace `R_t \cap N_t` in `R_t`.
   Hence
   \[
     \#\text{classes}_t = q^{r_t},\qquad
     r_t = \operatorname{rank}\bigl(W_{\ge t} H_{T-t}\big|_{R_t}\bigr).
   \]
   Over GF(2): `#classes_t = 2^{r_t}` and persistent bits
   `max_t r_t`.

2. **Transition compatibility.**  For every `x, x'` with `x - x' in N_t` and
   every `u in U`,
   \[
     A(x-x') \in N_{t+1}.
   \]
   Also the observed output at layer `t` is constant on a class.  Therefore the
   layer-wise quotient has well-defined transitions
   `[x]_t -> [Ax + Bu]_{t+1}` and well-defined outputs.  The quotient machine
   has state space `R_t/(R_t\cap N_t)` of dimension `r_t` and reproduces the
   exact observed behavior for all `x_0 in X_0` and all allowed input
   trajectories.

3. **Minimality.**  Let `R'` be any deterministic causal replacement with the
   same interface and allowed inputs/outputs, whose state at layer `t` may be
   arbitrary (not necessarily a linear quotient of `R`).  Then `R'` must have
   at least `q^{r_t}` reachable states at layer `t`.  If `R'` is a linear
   state-space realization over `F` with layer state dimension `m_t`, then
   `m_t >= r_t` at every layer.  The quotient of (2) attains equality, so the
   exact minimal persistent bit cost over GF(2) is `max_t r_t`.

4. **Quotient-of-R versus arbitrary replacement.**  Among linear quotients
   `Q_t` of `R`, a quotient merges only residual-equivalent states iff
   `ker Q_t ⊆ R_t\cap N_t`; the maximal such kernel is `N_t`, giving dimension
   `r_t`.  Hence the optimal quotient and the optimal arbitrary deterministic
   replacement have the same state count `q^{r_t}` at each layer.  Nonlinear
   encoding cannot reduce state count.

**Proof.**
(1) For two states `x,x'` and a common continuation sequence
`(u_t,...,u_{T-1})`, linearity gives identical input contributions; the
observed future output difference is `W_{\ge t} H_{T-t}(x-x')`, independent of
the continuation.  It vanishes for every continuation iff `x-x' in N_t`.  The
residual function is linear in `x` up to the common input term, so classes are
cosets of `ker` restricted to `R_t`.  The number of cosets is
`|R_t|/|R_t\cap N_t| = q^{rank(W H |_{R_t})}`.

(2) If `x-x' in N_t`, then every future row `w C A^r` for `r=0..T-t` vanishes
on `x-x'`.  The future rows at layer `t+1` are `w C A^{r'}` for
`r'=0..T-t-1`; applied to `A(x-x')` they equal the layer-`t` row `w C A^{r'+1}`
on `x-x'`, which is zero.  The time-`t` observed output is the `r=0` part of
`N_t`, so it is constant on a class.  Transitions therefore descend to
cosets; the quotient transition is linear plus the input term and reproduces
the same outputs by induction on the horizon.

(3) Every one of the `q^{r_t}` residual classes at layer `t` is reachable by
definition of `R_t`, and two different classes differ on some continuation
input sequence.  If two reachable histories in different classes led to the
same state of `R'`, then feeding that distinguishing continuation would make
`R'` emit the same outputs in both cases, contradicting exact reproduction.
Thus the map from residual classes to states of `R'` is injective, giving the
state-count lower bound and `m_t >= r_t` for a linear state space.  Part (2)
constructs an attaining system.

(4) A quotient of `R` that merges two states in different classes would merge
states with different residual functions, contradicting exactness; any
kernel smaller than `R_t\cap N_t` is contained in it, so maximal dimension of
surviving quotient state space is `r_t`.  The same counting lower bound applies
to arbitrary deterministic replacements. ∎

**Caveats stated explicitly.**

- The theorem is a free-clock/layer-addition theorem in the sense of the
  Round-3 transducer convention: layer `t` may use the layer-dependent quotient
  `Q_t`.  A single time-invariant linear machine (fixed `A',B',C'` for all
  layers, no layer transitions) has the same lower bound `m >= max_t r_t`, but
  achievability is not automatic because the kernels `N_t` need not be
  compatible with one fixed autonomous transition; see §7 open risks.
- Ranks are field-sensitive.  All verified examples are GF(2); the proof is
  field-independent, but no rational-field rank is substituted for a GF(2)
  rank in the linear-system claims.

### Theorem 2 (Contextual Hankel operator and minimal linear state dimension)

Fix `X_0={0}` and product input subspace `U` for a time-invariant system
`(A,B,C)`.  At cut `t in {0,...,T}`, let `M_t` be the block matrix whose rows
are future observed output coordinates at times `t+r` (`r=0..T-t`) and whose
columns are past input coordinates at times `j=0..t-1` (a basis of `U` at each
time).  With `s = t-1-j`, the entry is

\[
  (M_t)_{(r,o),\,(s,i)} = \bigl(W C A^{r+s} B\bigr)_{o,i}.
\]

Then:

1. `rank(M_t) = r_t` of Theorem 1, and the columns of `M_t` span the image of
   the past-input state map at layer `t`; adding `A^t X_0` columns gives the
   general-initial-state version (`contextual_hankel_matrix`).
2. For fixed zero initial state, the minimal linear state dimension at layer
   `t` needed to realize the observed input-output behavior equals `rank(M_t)`,
   and the minimal persistent bit cost with free clock/layer transitions is
   `max_t rank(M_t) = max_t r_t`.
3. If all outputs are observed and `U` is full (`B` spans its reachable
   subspace), then for `T >= 2n-1`, `max_t r_t` equals the rank of the classical
   infinite block Hankel matrix `(W C A^{i+j} B)_{i,j>=0}`, i.e. the dimension
   of the reachable-observable subspace.

**Proof.**  A past input `u_j` contributes `A^{t-1-j} B u_j` to `x_t`; a future
output at time `t+r` is `W C A^r x_t` plus future-input contributions (zero for
this matrix).  Hence `M_t = (W_{\ge t} H_{T-t})\, \mathcal R_t`, where
`\mathcal R_t` has columns `A^{t-1-j}B u`; its image is the control-reachable
part of `R_t`.  Rank of a product equals the rank restricted to the column
image, giving `rank(M_t)=r_t`.  Minimality follows from Theorem 1(3) applied to
each layer; the block Hankel equality for long horizons follows because the
reachability space stabilizes by `t=n` and observability rows over `n` steps
suffice (Cayley-Hamilton), so cut `t=n` sees the full reachable-observable
subspace once `T-n >= n-1`. ∎

### Theorem 3 (Ordinary observability rank, reachable restriction, and allowed input subspace)

Let `\rho_{obs}(A,C) = rank([C;CA;\dots;CA^{n-1}])` be ordinary observability
rank; let `H_T` use all observed times `0..T` and full output quotient unless
stated.

1. **Full initial set and full observed trajectory.**  If `X_0=F^n` and `W`
   observes the full output trajectory, then
   \[
     \max_{0\le t\le T} r_t = r_0 = \operatorname{rank}(W_{\ge 0}H_T)
   \]
   independently of `U` and reachability.  In fact every future-row stack at
   layer `t` is a subset of the layer-0 row stack on `F^n`, so `r_t <= r_0`,
   while `t=0` attains `r_0`.
   Consequently, the contextual quotient equals the finite-horizon
   observability rank `rank([C;...;CA^T])`; it equals ordinary observability
   rank `\rho_{obs}` iff the observability row space has stabilized:
   `rank(H_T) = rank(H_{n-1})`, which holds in particular whenever `T >= n-1`.
2. **Output quotient `W`.**  If `W` is not injective on the image of the
   observed output map, the contextual rank is the rank of `W` composed with
   the observability operator, hence can be strictly smaller than
   `\rho_{obs}` even when `T >= n-1`.  The exact condition for equality at the
   full initial set is `rank(W H_T|\_{F^n}) = rank(H_{n-1})`, i.e.
   `ker W \cap im(H_T) = {0}` (when `T` is stabilized).  Empty `W` gives
   `r_t=0` for all `t`, hence 0 persistent bits, satisfying the empty-context
   sanity limit.  Full state observation at `t=0` gives `2^n` classes and `n`
   persistent bits, satisfying the fully-distinguishing-environment limit.
3. **Reachable-state restriction.**  At layer `t` the relevant differential
   state space with initial set `X_0` is
   `S_t = A^t X_0 + R_t^{ctrl}`, where `R_t^{ctrl}` is the zero-initial
   control-reachable subspace.  Restricting to reachable states alone
   (`X_0=0`) preserves the contextual quotient at layer `t` iff
   \[
     \operatorname{rank}\bigl(W_{\ge t} H_{T-t}\big|_{S_t}\bigr)
     =
     \operatorname{rank}\bigl(W_{\ge t} H_{T-t}\big|_{R_t^{ctrl}}\bigr),
   \]
   equivalently the initial-state image
   `W_{\ge t} H_{T-t}(A^t X_0)` is contained in the control-reachable image
   `W_{\ge t} H_{T-t}(R_t^{ctrl})`.  Sufficient conditions: `X_0={0}`; or
   `A^t X_0 subset R_t^{ctrl}` for all `t`; or `W` annihilates the initial-state
   contribution.  It fails when `X_0` has an observable direction that no
   allowed input reaches (explicit counterexample §3.3).
4. **Fixed zero initial state and free inputs.**  If `X_0={0}`, `U` is full and
   `T >= 2n-1`, the persistent bits equal `rank(H_{n-1}|_{R_\infty})`, the
   dimension of the observable part of the reachable subspace; this equals
   `\rho_{obs}` iff the reachable subspace is separated by the observable rows
   (`rank(H_{n-1}|_{R_\infty}) = rank(H_{n-1})`).
5. **Role of allowed open-loop input subspace `U`.**  For linear systems with
   additive inputs independent of state, residual differences between two
   states cancel the input term on any common continuation.  Therefore the
   layer-0 quotient rank `r_0 = rank(W H_T|_{X_0})` is independent of `U`.
   `U` affects only the control-reachable subspace `R_t^{ctrl}` at `t>0` and
   the fixed-zero-initial Hankel ranks.  Explicit examples in §3.4 show both:
   the layer-0 class count is unchanged while the persistent/Hankel rank
   changes.  This is why a formula using `U` must apply it to `R_t` and the
   Hankel operator, not to the initial-state observability kernel.

**Proof.**  (1) For `x_0 in F^n`, the observed output at time `t+r` from the
initial state is `W C A^{t+r}x_0`; the stacked rows for `t..T` are rows
`t..T` of `H_T`, a sub-stack of the layer-0 stack.  Rank of a sub-stack is at
most rank of the full stack on `F^n`; restricting further to any subspace
cannot increase rank.  Thus `r_t <= r_0`, and `t=0` gives equality.  Stabilized
row-space equality is the standard Cayley-Hamilton statement.  (2) `W` is a
left factor: `rank(W H_T)=rank(H_T) - dim(ker W \cap im H_T)` for the
stabilized rows.  Empty `W` has zero rows; full `W` at `t=0` contains `I`.
(3) `dim W H(S_t)` equals `dim W H(R) + dim W H(A^tX_0)` minus intersection;
equality is exactly containment of the image of `A^t X_0` in the image of
`R_t^{ctrl}`.  (4) Standard Kalman/Ho-Kalman stabilization argument as in
Theorem 2(3).  (5) For a fixed continuation `u`, the two trajectories from
`x_0,x'_0` under the same `u` differ at time `t` by `A^t(x_0-x'_0)` and the
input term is identical; hence residual difference `W_{\ge t}H_{T-t}A^t(x_0-x'_0)`
does not contain `u`.  At layer 0 this is `W H_T(x_0-x'_0)`. ∎

### Theorem 4 (Output feedback using only the observed quotient preserves residual equivalence)

Consider a deterministic feedback environment `E` coupled to the block at each
step.  At time `t`, `E` observes only a deterministic function of the
task-observed outputs `W y_0,...,W y_t` (plus its own initial state, fixed and
common to compared runs), and chooses the input `u_t` deterministically from
that history and its internal state.  (The internal state may have arbitrary
memory, as long as it is driven only by the observed W-history.)

Then for any two block states `x,x'` at the same layer with the same
environment state, their closed-loop task-observed output streams over horizon
`T` coincide iff

\[
  W C A^t (x-x') = 0 \qquad \text{for all } t=0,\dots,T.
\]

That is, the residual equivalence relation on the state space is exactly the
open-loop contextual equivalence relation of Theorem 1, independent of the
feedback policy.

**Proof.**  Induct on `t`.  At `t=0`, outputs are `W C x` and `W C x'`; if they
differ the streams differ.  If outputs agree for all steps `< t`, then the
policy has seen the same observed history in both runs and emits the same
inputs `u_s` for `s<t`.  Since the dynamics are linear and the input terms
cancel, the state difference at time `t` is `A^t(x-x')`, so the observed output
difference at `t` is `W C A^t(x-x')`.  If it is nonzero the streams diverge at
the first such `t`; if it is zero for every `t`, induction shows outputs agree
for all `t`.  Conversely if every term is zero, induction gives identical
outputs under any such policy. ∎

**What feedback can still change.**

- The theorem is about the residual equivalence relation on the state space,
  not the reachable subset under a fixed feedback policy: a fixed policy can
  restrict or nonlinearize the reachable states at later layers, and feedback
  changes the input-output Hankel/Hankel-rank question for a fixed initial
  state because the allowed input trajectories are state/output-dependent and
  need not form a subspace.
- If the feedback uses **more information than the task quotient `W`**
  (extra output coordinates or internal state), the input difference no longer
  cancels and both directions can break: state feedback can merge classes
  (`rank 2 -> 1`, §3.5) and extra-observation feedback can split classes
  (`rank 1 -> 2`, §3.5).  Nonlinear feedback on extra observations produces a
  3-class non-affine partition (§3.5).

### Theorem 5 (Static tensor contextual rank = rank of the restricted/composed linear map)

Let `M: F_2^p -> F_2^q`, `U <= F_2^p` a subspace basis, and `W` an observed
output quotient with independent row basis on `F_2^q`.  Let
`r = rank(W M|_U)`.  Then:

1. The `0/1` input-output flattening matrix of the graph tensor of `W M|_U`
   has exact rational rank `2^r` (equivalently complex amplitude rank `2^r`),
   and
   \[
     \log_2 \operatorname{rank}_{\mathbb Q}(\text{flattening}) = r.
   \]
   For a field `F_q` replacing GF(2), raw flattening rank is `q^r` and
   `log_q` equals `r`.
2. Equivalently, over the support subspace
   `C = {(z, (W M)z) : z in U}`, `dim C = dim U = k`,
   `dim proj_input C = k`, `dim proj_output C = r`, so the support-space
   flattening formula `dim proj_U C + dim proj_V C - k` gives `r` in log base
   `q`.

**Proof.**  Order rows by `z in span(U)`.  Each row has a single `1`, in the
column indexed by `W M z`.  Rows are equal iff their observed values agree.
The set of distinct rows is exactly the image `W M(U)`, of size `2^r`.  Those
rows are distinct standard basis vectors of the output-value space, hence
linearly independent; the rank is exactly the number of distinct rows `2^r`.
The subspace dimension formula is the standard graph-tensor flattening
identity (also cited in the Round-1 brief) and gives the same result. ∎

### Theorem 6 (Minimum-rank replacements under different declared classes)

Fix `M: F_2^p -> F_2^q`, `U <= F_2^p`, `W` as in Theorem 5, and
`r = rank(W M|_U)`.

1. **Unrestricted linear operators.**  Among all linear
   `S: F_2^p -> F_2^q` satisfying `W S|_U = W M|_U`,
   \[
     \min_S \operatorname{rank}(S) = r.
   \]
   The lower bound is `rank(W S|_U) <= rank(S)`.  Attainment: choose a linear
   section `s: im(W) -> F_2^q` with `W s = id_{im(W)}`, set
   `S(u) = s(W M u)` for `u in U` and `S=0` on a complement of `U`.  Then
   `rank S = r` and `W S|_U = W M|_U`.  This holds for full-operator
   replacements and for matrix replacements on the declared flattening.
2. **Declared product/local block class.**  The bound need not be attained.
   On `F_2^4 = F_2^2 \otimes F_2^2`, let `M=I_4`, `U=span(v)` with
   `v=|00>+|11>`, `W=I`.  Then `r=rank(v)=1`, and an unrestricted rank-1
   operator attains equality.  Any party-local replacement is `S=A\otimes B`
   with `rank(S)=rank(A)rank(B) in {1,2,4}`.  A rank-1 or rank-2 product
   operator maps every vector to a product vector or zero; the entangled
   vector `v` is not product, so no rank-1/2 product operator maps `v` to
   `v`.  Exhaustive check over all 256 GF(2) 2x2 pairs finds exact product
   replacements only at rank 4 (six of them).  Hence minimum local rank is 4
   > `r=1`.
3. **Declared multipartite tensor class (CP rank).**  Let `S` be a 3-party
   tensor over `F_2^2 \otimes F_2^2 \otimes F_2^2`, and require equality of the
   full `A|BC` flattening (`U` full, `W` flat identity).  The W-state
   `W=|100>+|010>+|001>` has `A|BC` flattening rank 2, so `r=2`; any 3-tensor
   with that flattening is exactly `W`, and its tensor (CP) rank is 3 over
   GF(2) and over C.  **Symbolic proof:** write the flattening matrix with rows
   indexed by `A` and columns by `BC=(00,01,10,11)`:
   `M = [[0,1,1,0],[1,0,0,0]]`.  Its row space is `span{E_00, E_01+E_10}` in
   the 2x2 `B,C` matrix representation.  If `W = sum_{i=1}^2 u_i \otimes N_i`
   were rank 2 with `N_i` rank-1 `B,C` matrices, then `N_i` would lie in that
   2D row space: `N_i = [[a,b],[b,0]]`, whose determinant is `b^2` (over GF(2)
   as well, `-b^2 = b^2`).  Rank 1 forces `b=0`, so every rank-1 matrix in the
   row space is a multiple of `E_00`; two such cannot span the 2D row space,
   contradiction.  The three-term decomposition
   `|1>|0>|0> + |0>|1>|0> + |0>|0>|1>` has rank 3; brute force over 27
   nonzero rank-1 tensors and 378 sums of at most two confirms no rank-≤2
   expression.  Thus min tensor rank replacement is 3, while the flattening
   contextual rank is only 2.  Under an unrestricted linear-map replacement
   class the same flattening is attained at rank 2.

**Interpretation.**  `r(T|U,W)` is exact for unrestricted linear-map / matrix
replacements.  It is only a lower bound for CP tensor rank and for
local/product-constrained replacements, and can be strictly loose; conversely,
if a replacement class contains only higher-rank objects (or all rank
`>=4` product operators as above), equality fails.  No unproved bridge from a
static tensor context rank to a causal or local-tensor minimal cost is
asserted.

### Theorem 7 (Dynamical bridge: when static contextual tensor rank equals memory, and why it generally does not)

Let `M_T` be the full trajectory linear map from the initial state and all
allowed input coordinates to the observed output trajectory at all observed
times, for zero offset and product `U^T`.  Let

\[
  R_{\text{full}} = \operatorname{rank}\bigl(W_{\text{traj}} M_T\big|_{X_0 \oplus U^T}\bigr)
\]

(where initial-state columns are included when `X_0 != {0}`).  The static
`log_2` flattening rank of the full input-to-output graph tensor is
`R_full`, and its raw rational amplitude rank is `2^{R_full}`.

1. **Proved inequality.**  For every layer `t`,
   `r_t <= R_full`; hence
   \[
     \text{minimal persistent bits} = \max_t r_t \le R_{\text{full}}
     = \log_2(\text{raw static flattening rank}),
   \]
   and raw flattening rank `2^{R_full} >= 2^{max_t r_t}` is an **upper bound**
   on minimal state count at any layer, not a lower bound.  Proof: the cut-t
   Hankel matrix (rows future outputs, columns initial + past inputs with
   future inputs zero) is a submatrix of `M_T` restricted to the allowed
   product input coordinates; its rank `r_t` is at most the rank `R_full` of
   the full matrix.  (With a non-product trajectory subspace `U_seq`, the
   cut matrix is a projection/minor of the full map only under compatibility
   assumptions; we state the inequality for product `U^T`, which is what the
   implementation checks.)
2. **Exact single-observed-time hypothesis.**  If only one time slice `t*` is
   observed (or only one time slice is required by the task), then
   `max_t r_t = R_full`, because the map to `y_{t*}` sums all initial and past
   input effects into state `x_{t*}` and its image rank is exactly
   `r_{t*}`.  This includes a memoryless map (`T=0`, only `y_0`) and a
   one-step graph tensor observed only at the final state.  The static `log2`
   flattening rank equals the contextual quotient rank/memory in this case.
3. **Strictness with multiple observed times.**  `r_t <= R_full` can be strict;
   equality holds iff `R_full = max_t r_t`, i.e. the full trajectory map's rank
   is attained at a single state cut (the output trajectory factors through one
   cut).  Scalar delay chain `x_{t+1}=u_t`, `y_t=x_t`, `x_0=0`, observed all
   times: memory is 1 bit at every layer `t>=1` (class counts `[1,2,...,2]`),
   while `R_full = T` and raw static flattening rank is `2^T` (T=2: 4; T=3: 8).
   Static rank is not causal memory; it counts independent output-time
   coordinates, not reusable state.
4. **CA one-step graph tensor.**  For linear elementary CA `F(x)=A x`
   (no input), the one-step graph tensor flattening has
   `log_2 rank_Q = rank_GF2(A)` and raw rank `2^{rank(A)}`.  Observing only the
   final state `y_1=C A x_0` with `C=I` from full `X_0` gives contextual
   quotient rank `rank(A)` (exact single-time case).  Observing both `x_0` and
   `x_1` gives quotient rank `n` (all initial states distinguished by `x_0`),
   while the static tensor log-rank stays `rank(A)`; for singular linear rules
   at `n=3` (`0,60,90,102,150`) the multi-time quotient is strictly larger
   (`3 > rank(A)`), while for invertible rules (`170,204,240`) both are 3.
   This is the precise sense in which static graph-tensor rank does not equal
   causal/observational memory once several time slices or initial conditions
   are observed.
5. **What is not asserted.**  We do not assert that static cut profiles,
   `g`, or a general tensor contextual rank lower-bound causal state dimension
   or communication.  The only proved bridge directions are the exact
   hypotheses in (2)/(4) and the one-sided inequality in (1).  In particular,
   using raw static tensor rank as a lower bound on memory bits is refuted by
   the delay chain (`raw rank 4` or `8`, memory bits 1).

---

## 3. Exact small counterexamples and separating examples

All numbers below are reproducible from `run_experiments.py` and asserted in
`tests/test_contextual_bridge.py`.

### 3.1 Shared fixtures

Canonical linear fixture: `n=2`, `A = [[0,1],[1,0]]` (swap), `B=e_0` scalar
input, `C` observes `x_0`, `T=2`, full `X_0`, full output `W`, all times
observed.

- Layer reachable difference dims `[2,2,2]`.
- Contextual ranks `[2,2,1]`; exact finite quotient class counts `[4,4,2]`;
  persistent bits `2`; classes are affine cosets; transitions well-defined.
- Zero initial state variant: ranks `[0,1,1]`, class counts `[1,2,2]`,
  persistent bits `1`.

Canonical nonlinear fixture: `n=2`, identity dynamics, single zero input, output
`h(x_0,x_1)=(x_0, x_0\cdot x_1)` at all times, `T=1`:
class counts `[3,3]`; classes `[[0,2],[1],[3]]` (sizes 2,1,1); persistent bits
`2`; not a power of two; not an affine-coset partition; linear part has rank 1.

Static tensor fixture: `M` swap 2x2, `U=span(e_0)`, `W` full gives `r=1` and
rational flattening rank 2; restricting `W` to output coordinate 0 gives `r=0`
and rational flattening rank 1.

### 3.2 Linear finite-quotient verification

`linear_finite_quotient_scan` checks 25 small systems: the fixtures, delay
chain, control examples, all 8 linear elementary rules on `n=3` with full and
single-cell sensors, and four `n=4` linear rule cases.  In every case exact
backward signatures on reachable layers satisfy
`class_counts == [2^{r_t}]`, persistent bits match, partitions are affine
cosets, and quotient transitions are well-defined.

Selected `n=3` CA results (`T=2`, full initial set, `U=0`, sensor `C=e_0`;
ordinary observability rank and layer ranks are identical at layer 0 because
`T=n-1`):

| rule | A-rank | ordinary obs rank | contextual ranks `[r_0,r_1,r_2]` | class counts |
|---:|---:|---:|---|---|
| 0 | 0 | 1 | `[1,0,0]` | `[2,1,1]` |
| 60 | 2 | 3 | `[3,2,1]` | `[8,4,2]` |
| 90 | 2 | 2 | `[2,1,1]` | `[4,2,2]` |
| 102 | 2 | 3 | `[3,2,1]` | `[8,4,2]` |
| 150 | 1 | 2 | `[2,1,1]` | `[4,2,2]` |
| 170 | 3 | 3 | `[3,2,1]` | `[8,4,2]` |
| 204 | 3 | 1 | `[1,1,1]` | `[2,2,2]` |
| 240 | 3 | 3 | `[3,2,1]` | `[8,4,2]` |

For full sensor `C=I` at `T=2`, layer-0 rank is 3 for every rule (observing
`x_0`), later ranks equal `rank(A^t)` (e.g. rule 150 `[3,1,1]`, rule 60
`[3,2,2]`), and the finite quotient matches.

### 3.3 Ordinary observability horizon and output-quotient failures

- Rule 170 (shift) on `n=3`, single sensor `C=e_0`: ordinary observability
  rank is 3.  Contextual layer-0 ranks for `T=0,1,2` are 1, 2, 3, matching
  `rank([C;...;CA^T])`; persistent bits are 1,2,3.  At `T=2=n-1` the
  contextual rank equals ordinary observability rank; strictly earlier horizons
  do not.
- For all 8 linear rules `n=3`, `C=e_0`, `T=2`: contextual layer-0 rank equals
  ordinary observability rank (table above), and finite quotient agrees.
- `A=I`, `C=I`, `n=2`, `T=1`: ordinary observability rank is 2; full `W` gives
  contextual ranks `[2,2]` and persistent bits 2; quotient `W` retaining only
  output coordinate 0 gives `[1,1]`, persistent bits 1; observing only time 0
  gives `[2,0]`, persistent bits 2.  This isolates the `W`/time restriction
  from the state dynamics.
- Empty `W` or empty `observed_times` gives rank 0 at every layer, class count
  1, persistent bits 0.

### 3.4 Reachability-restriction condition and allowed input subspace `U`

`A=I_2`, `B=e_0`, `X_0=span(e_1)`, `T=1`, full observation:

| context | full ranks | reachable-only ranks | persistent bits | restriction preserves every layer? |
|---|---|---|---|---|
| `C=I` (observes both) | `[1,2]` | `[0,1]` | full 2, reach-only 1 | no |
| `C` observes only `e_0` | `[0,1]` | `[0,1]` | both 1 | yes |

The second row is sufficient because the only initial direction `e_1` is
unobservable; the first fails because observable initial direction `e_1` is
never reachable from the input `e_0`.  In the full `X_0`, full control case
(`B=I_2`) ranks are full `[2,2]` vs reachable-only `[0,2]`: layer 0 differs but
persistent max 2 coincides; hence the exact condition must be checked
layerwise, not just on the max.

Allowed input subspace example (`A=I_2`, `B=e_0`, `C=I_2`, `T=1`, full
observation):

- `X_0=span(e_1)`: layer-0 quotient rank is 1 for both `U` full and `U={0}`
  (input cancels on common continuations).  Persistent bits are 2 for full `U`
  vs 1 for `U={0}`; layer-1 reachable difference dims are 2 vs 1; fixed-zero
  Hankel rank at cut 1 is 1 vs 0.
- Fixed zero initial state (`C=e_0` observed): full `U` gives ranks `[0,1]`
  and persistent bits 1; `U={0}` gives `[0,0]` and 0 bits; Hankel rank at cut
  1 is 1 vs 0.

### 3.5 Nonlinear and feedback counterexamples

1. **Nonlinear output** (`h=(x_0, x_0 x_1)` on 2 bits, identity dynamics):
   classes `{0,2}`, `{1}`, `{3}`; class count 3 (not `2^r`), partition sizes
   2,1,1 (not cosets).  Any linear observability rank predicts a power of two;
   the linear part `x_0` has rank 1, giving 2 classes, which misses the actual
   3 classes.
2. **CA-specific nonlinearity**: Rule 110 `w=2,h=2`, zero initial, final
   interior returned (lane 6 convention): reachable counts `[1,2,3]`, quotient
   class counts `[1,2,3]`, max classes 3, persistent bits 2; Rule 110 is not
   GF(2)-affine, so `linear_observability_profile` returns `None`.  This is an
   independent reproduction of lane 6's nonlinear null result and a concrete
   example where the linear rank formula has no object to apply to.
3. **Non-subspace allowed input set**: memoryless `x_1=B u_0`, `B=C=I_2`,
   zero initial, only `y_1` observed; allowed input set `{00,01,10}` (not a
   subspace; its span has 4 elements).  Actual observed image has 3 classes;
   any formula using the span gives `2^2=4`.  The subspace hypothesis on `U` is
   essential for the exact `q^r` count.
4. **Output feedback using exactly task-observed `W`** (Theorem 4): on the
   2-bit swap system `A=swap`, `B=e_0`, `C=e_0`, `T=2`, all 19 enumerated
   policies (16 time-dependent memoryless plus 3 history-dependent) yield the
   same 4-class partition as the open-loop quotient at layer 0.
5. **State feedback breaks the formula**: same swap system but environment sees
   full state and applies `u_t=x_1`.  Open-loop rank is 2 / 4 classes; closed
   loop `(x_0,x_1)->(0,x_0)` has observability rank 1 at layer 0 and the
   2-class partition `{0,2},{1,3}`.  State-dependent inputs cancel the state
   difference in a way output-only feedback cannot.
6. **Extra-observation feedback splits classes**: `A=I_2`, `B=e_0`, `C=I_2`,
   task `W` only observes `y_0=x_0`, `T=1`; open-loop quotient has rank 1, 2
   classes.  Environment sees `y_1=x_1` and applies `u_t=y_1`; task stream
   `(x_0, x_0+x_1)` distinguishes all 4 states (rank 2, 4 classes).
7. **Nonlinear feedback gives 3 non-affine classes**: same extra-observation
   system, environment applies `u_t = y_0 \cdot y_1`.  Task streams split the
   4 states into 3 classes `{0,2},{1},{3}` (sizes 2,1,1); not a power of two
   and not cosets.

### 3.6 Static tensor rank, replacement classes, and dynamical gaps

- Four exact rational flattening checks: swap map with restriction
  `U=span(e_0)`, `W` full gives `r=1`, rank_Q=2; `W` killing output coordinate
  1 gives `r=0`, rank_Q=1; a 3x3 map on dim-2 `U` gives `r=2`, rank_Q=4; zero
  map gives `r=0`, rank_Q=1.  All match `2^r`.
- Unconstrained replacement: three small cases exhaustively enumerate all 16
  GF(2) matrices `S: F_2^2 -> F_2^2`; minimum rank equals `r` in each case
  (1, 1, 0), and the explicit section-lift construction attains it with exact
  equality `W S|_U = W M|_U`.
- Local/product Bell obstruction: `I_4` restricted to `U=span(|00>+|11>)`
  with `W=I` has `r=1`; unrestricted lift rank 1; exhaustive 256 product
  operators find 6 exact replacements, all rank 4; no product replacement of
  rank 1 or 2.
- W-state: `A|BC` flattening rank 2; exhaustive 27 rank-1 tensors and 378
  sums of at most two confirm not representable with ≤2 product terms; the
  explicit 3-term decomposition matches; CP rank 3 while static flattening
  rank is 2.
- CA one-step graph tensor (linear rules `n=3`): static `log2` rank equals
  `rank(A)` for all 8 rules, and exactly equals the single-final-time
  contextual persistent bits for all 8.  Observing both `x_0` and `x_1` makes
  persistent bits 3 for all rules; when `rank(A)<3` this is strictly larger
  than the static log-rank (rules 0,60,90,102,150); for invertible rules
  170,204,240 it is equal.
- Delay chain (`A=0`, `B=1`, `C=1`, zero initial, all times observed):
  `T=2`: contextual ranks `[0,1,1]`, persistent 1 bit; full input-output map
  rank 2; static raw flattening rank 4.  `T=3`: ranks `[0,1,1,1]`, persistent
  1 bit; map rank 3; raw flattening rank 8.  This refutes any assertion that
  raw static tensor rank lower-bounds causal memory; only the proved inequality
  `memory bits <= log2 raw static rank` holds.

---

## 4. Correspondence summary (what equals what, when)

| Object | Exact statement | Hypotheses | Failure mode |
|---|---|---|---|
| Finite-state contextual quotient vs linear rank | `#classes_t = 2^{r_t}`, persistent bits `max_t r_t`; quotient classes are affine cosets; linear quotient attains the Myhill-Nerode lower bound | finite-horizon linear system over GF(2); product `U`; deterministic exact replacement; free clock/layer transitions | nonlinear output/state (`3` classes, non-affine); non-subspace input set (`3` vs `4`); non-linear/extra-info feedback |
| Contextual Hankel rank vs state quotient | `rank(M_t) = r_t`; fixed-zero minimum linear state dim = `max_t rank(M_t)` | zero initial state, product input subspace, linear dynamics | initial-state columns need `A^t X_0` added; general trajectory `U_seq` needs projection; time-invariant (non-layer) machine not asserted |
| Contextual quotient vs ordinary observability rank | exact when `X_0=F^n` (or rank-qualified), `W` injective on observed image, and `T>=n-1` (stabilized rows) | full initial set, full observed trajectory, stabilized horizon | horizon too short (`T<n-1`), W/time restriction kills rows, reachable/initial subspace restriction |
| Reachable-state restriction | preserves layer quotient iff initial image `W H (A^t X_0)` is contained in control-reachable image | layerwise; use `S_t=A^tX_0+R_t^{ctrl}` otherwise | observable initial direction not reachable (`rank 2` vs `1`); max persistent bits can coincide while layerwise classes differ |
| Allowed input subspace `U` | does not change layer-0 initial-state residual equivalence; changes `R_t^{ctrl}` and fixed-zero Hankel rank | linear additive inputs, common continuation set | state-dependent/feedback inputs break input cancellation; non-subspace `U` breaks power-of-two counts |
| Output feedback | deterministic feedback on task-observed W-history preserves the residual equivalence relation on state space | feedback observes no more than task W; fixed common env state | extra observations/state feedback breaks both directions; nonlinear feedback produces non-affine partitions; reachable subsets/Hankel can still change |
| Static tensor `r(T\|U,W)` | `log_2` rational/complex flattening rank `= rank(W M\|_U)` for a linear map/graph tensor | finite field GF(2), linear map graph tensor, input restriction `U`, output quotient `W` | nonlinear graph tensors; mismeasuring raw amplitude rank vs log rank |
| Min-rank replacement | unrestricted linear operator min rank `= r(T\|U,W)` | arbitrary linear S on same spaces | product/local class (Bell: 4 vs 1); CP tensor class (W-state: 3 vs 2); local CP rank can be larger or infeasible |
| Static tensor vs causal memory | single observed time slice: `log2 static rank = memory`; multiple times: only `memory bits <= log2 raw rank`, strict delay chain | product `U^T`, linear time-invariant system, full initial or zero initial as stated | multi-time output trajectory (delay chain: memory 1 vs static log rank T); CA multi-time observation (n vs `rank A`); never use static rank as a lower bound |

---

## 5. Relation to other Round-3 lanes and open risks

1. **Shared fixture / lane 1 (definitions).**  `fixtures.py` provides candidate
   canonical linear and nonlinear fixtures with expected class counts/ranks.
   Lane 1's finite-state contextual quotient definition should reproduce the
   linear fixture's `[4,4,2]` classes and the nonlinear fixture's `[3,3]`
   non-power-of-two classes; this lane's exact backward-signature routine is
   independent code, so agreement is a useful cross-check.  The lane-1
   composition/feedback inequalities are not duplicated here; our feedback
   theorem is specifically about the linear output-feedback collapse.
2. **Lane 6 (transducer benchmark).**  Our Rule 110 `w=2,h=2,zero,
   final_interior=True` quotient `[1,2,3]` matches the lane-6 benchmark, and
   our finite quotient reproduces the linear observability counts on all 8
   linear rules.  The lane-6 free-boundary quotient is a worst-case upper
   bound for coupled exterior environments; our theorem identifies the exact
   linear rank when the boundary alphabet is a product subspace and initial
   state toggles.
3. **Lane 3 (tensor/linear context).**  Our Theorems 5–7 provide the exact
   linear-map rank statement for `r(T|U,W)`, the unconstrained replacement
   attainment proof, and explicit failures under CP/local constraints.  Any
   claim that a static tensor contextual rank lower-bounds causal memory or
   communication still requires an additional bridge proof; the delay-chain
   and multi-time CA counterexamples show the naive bridge is false.
4. **Lane 7 (observability/control).**  The contextual quotient equals the
   finite-horizon observability rank and matches lane-7 linear observability
   tables when `X_0` is full and horizon is stabilized; our exact image
   condition explains why reachable-only restriction can miss observable
   initial directions.
5. **Open risks / questions.**
   - Time-invariant single-machine minimal dimension: our achievability uses
     layer-dependent quotient spaces/transitions (free clock convention).
     Whether the same `max_t r_t` is attainable by one fixed linear
     `(A',B',C')` on finite horizon without layer transitions is not proved;
     a fixed machine can require a larger state space due to incompatible
     kernels `N_t`.  This is a real distinction for simulator implementations
     that do not pay interface/clock maps; future work should compute
     time-invariant minimal realization for finite horizons or restrict to
     infinite/steady behavior where classical Ho-Kalman applies.
   - General trajectory subspace `U_seq` (non-product, input sequences coupled
     across time) is defined in the formulas but only product `U^T` is
     exhaustively implemented; a projected-reachability implementation is
     needed for environment-induced time-correlated input streams.
   - Field sensitivity: all linear-system claims and examples are GF(2).  The
     proofs are field-independent but rank can differ over Q or R; no claim
     transfers rational tensor ranks to GF(2) dynamical ranks except the
     explicitly computed static rational flattenings.
   - CP rank/min replacement under local tensor networks for general multi-party
     tensors is not classified; W-state and Bell are exact finite witnesses
     only.  Product/local rank obstruction may depend on the declared tensor
     network topology.
   - Our nonlinear feedback counterexamples use a deterministic environment
     with access to outputs outside the task quotient `W` or full state; in a
     physical boundary coupling only boundary outputs are available, so the
     exactly-observed-case collapse (Theorem 4) applies unless extra sensors
     or internal-state sharing are explicitly declared.
   - The static tensor evidence uses rational rank of the 0/1 flattening matrix
     over Q; this equals complex amplitude rank for these 0/1 matrices and is
     reported exactly, not as a numerical SVD certificate.  Other cut
     partitions/port bundlings are not enumerated here; lane 3/10 own the
     broader tensor atlas.

---

## 6. Claim ledger pointer

See `experiments/contextual_bridge/claims.tsv` for the canonical ledger with
statuses, evidence pointers, assumptions, and strongest objections.  All claims
below are `proved` by the symbolic arguments above and/or exact small
verification, except the Rule 110 CA quotient which is independently
reproduced from lane 6.
