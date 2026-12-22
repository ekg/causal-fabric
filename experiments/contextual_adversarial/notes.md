# Lane 7 — adversarial replication of contextual complexity \(C(R\mid E)\) (Round 3)

Status labels follow the repository protocol: **proved**, **independently
reproduced**, **numerically supported**, **conjectural**, **refuted**.  Every
number below is exact integer/Fraction/GF(2) arithmetic; no floating point is
used in any certificate.  This lane imports only its own modules and the
standard library, not `seed.py` or another Round-3 lane.

## Files and reproduction

- `experiments/contextual_adversarial/finite_state.py` — finite-state
  contextual quotient, limits, monotonicity.
- `experiments/contextual_adversarial/linear_context.py` — linear contextual
  rank theorem, structured failure, observability/reachability/Hankel ranks.
- `experiments/contextual_adversarial/coarse_grain.py` — Rule 90 closed-ring
  and open-block coarse-graining checkers.
- `experiments/contextual_adversarial/gluing.py` — identical-cut-spectra
  gluing witness, port/frame attacks, minimal collision search.
- `experiments/contextual_adversarial/run_all.py` — writes deterministic
  `results.json`.
- `tests/test_contextual_adversarial.py` — 8 exact test functions.
- `experiments/contextual_adversarial/claims.tsv` — lane-local claim ledger.

From the repository root:

```bash
python3 -m experiments.contextual_adversarial.run_all
python3 -m pytest -q tests/test_contextual_adversarial.py
```

Current result: `8 passed`, `results.json` regenerated deterministically.

## 1. Finite-state contextual quotient (`finite_state.py`)

### Declared model

A Moore machine is \(R=(X,\Sigma,\delta,\lambda)\); a Mealy machine has
\(\lambda(x,a)\).  An **open-loop context** is
\(E=(\Sigma_E,\mathrm{obs},X_0,H)\) with \(\Sigma_E\subseteq\Sigma\), an
observation map \(\mathrm{obs}\) on raw outputs, initial set \(X_0\), and
horizon \(H\) (None = infinite).  Two reachable states are contextually
equivalent iff all observed output traces agree for all words over
\(\Sigma_E\) up to horizon \(H\).  The replacement class is a state-only
quotient of \(R\); cost is both class count and persistent bits
\(\lceil\log_2 \#\text{classes}\rceil\).

### Strict separation from ordinary minimisation

Smallest witness: a **2-state Mealy machine** with \(\Sigma=\{a,b\}\), states
`0,1`, initial `(0,)`, transitions \(\delta(a)\) toggles `0<->1`, \(\delta(b)\)
holds state, outputs \(\lambda(\_,a)=0\) everywhere, and
\(\lambda(0,b)=0,\lambda(1,b)=1\).

| context | reachable classes | bits | note |
|---|---:|---:|---|
| full alphabet `{a,b}`, identity observation | 2 | 1 | ordinary minimum; `b` separates states |
| environment alphabet `{a}`, identity observation | **1** | **0** | both states reachable under `{a}`; all outputs 0 |
| 1-state replacement emitting 0 on `a` | 1 | 0 | matches all tested words up to length 4; structurally exact |

Thus contextual quotient genuinely differs from ordinary minimisation, and
**reachable-state restriction does not explain it** (both states are reachable
under `{a}`).  However, it is exactly ordinary automaton minimisation after
input restriction (constrained-input Myhill–Nerode / don't-care minimisation).

A second 3-state Moore identity machine with raw outputs `0,1,2`, observed
through `0,1->u, 2->v`, has ordinary classes 3 and contextual classes 2; all
states are reachable.  This is exactly ordinary minimisation after output
coarsening (partial observation).

**Trivialisation result.** For every audited open-loop finite-state context,
the contextual quotient is ordinary partition refinement of the
alphabet-restricted, observation-filtered, reachability-restricted machine;
contextual class count is always \(\le\) ordinary minimal class count.  No
additional contextual invariant appears beyond standard restricted/partial
automata minimisation.  Feedback contexts reduce to ordinary minimisation of
the reachable product machine (see below).

### Empty-context and full-context limits

- **Empty observation:** on every tested nonempty reachable state set, the
  contextual partition has exactly **1 class**, hence persistent bits
  \(\lceil\log_2 1\rceil=0\).  However, the minimal realisation still has one
  state/class; if \(C\) is defined as a **state count**, the empty-context
  limit is \(1\), not \(0\).  The brief's \(C=0\) limit is consistent only
  with persistent-bit units or allowing an empty state fibration.  Mixing
  these units is a definition error, not a theorem.
- **Full context:** alphabet = full \(\Sigma\), identity observation,
  infinite horizon, full initial/reachable set.  Contextual partition classes
  equal an independent pair-marking ordinary minimiser exactly:
  - exhaustive 2-state Moore machines on `{a,b}`, outputs `{0,1}`, 3 nonempty
    initial sets: 64 machines, 192 full-limit checks, 576 empty checks, 2304
    contextual-\(\le\)-ordinary checks; all pass;
  - exhaustive 2-state Mealy machines on `{a,b}`, outputs `{0,1}`, 3 initial
    sets: 256 machines, 768 full-limit checks, 768 empty checks, 4608
    contextual-\(\le\)-ordinary checks; all pass.

### Monotonicity under environment refinement

Let \(E_1\preceq E_2\) mean: \(\Sigma_{E_1}\subseteq\Sigma_{E_2}\),
\(\mathrm{obs}_{E_2}\) refines \(\mathrm{obs}_{E_1}\) (same fine observation
implies same coarse observation), \(X_{0,E_1}\subseteq X_{0,E_2}\), and
\(H_{E_1}\le H_{E_2}\) (None = \(\infty\)).

**Proved (open-loop):** under these hypotheses every \(E_2\)-signature
contains an \(E_1\)-signature on all states, and the \(E_1\)-reachable set is
contained in the \(E_2\)-reachable set.  Hence the \(E_2\) partition refines
\(E_1\), and every \(E_1\) class meeting its reachable set contains at least
one \(E_2\) class; therefore
\[
C(R\mid E_1)\le C(R\mid E_2).
\]
Exhaustive check over all 64 two-state Moore machines and 36 contexts each
(16800 ordered refinement pairs) found **0 failures**.

**Counterexample 1 — initial sets not nested.** 3-state Moore identity
machine with outputs 0,1,2: \(E_1\) observes `0,1->0; 2->1` and starts in all
3 states (2 classes, 1 bit); \(E_2\) observes identity (strictly finer) but
starts only in state 0 (1 class, 0 bits).  Refinement of observation does not
imply monotonicity if initial/reachable sets are not included in the order.

**Counterexample 2 — feedback observation changes reachability.** A 3-state
Moore machine (raw outputs 0,1,2; input `a` cycles states, `b` holds state)
coupled to a 2-state environment \(Q=\{0,1\}\), \(q_0=0\), actions
\(\mu(0)=a,\mu(1)=b\), transition \(\eta(q,z)=0\) if \(z=0\) else 1, with raw
product output.  Both environments have the same \(Q,\mu,\eta\); only the
environment's observation map differs:
- \(E_1\): `0,1->0; 2->1` (coarse); reachable product has 4 states, product
  quotient classes **4** (bits 2).
- \(E_2\): identity (strictly finer); reachable product has 3 states, product
  quotient classes **3** (bits 2).

The classes drop from 4 to 3 under observation refinement because the
feedback environment steers the reachable set.  Thus monotonicity requires
fixed reachability/transition policy (or observation-independent dynamics);
observation refinement alone is insufficient for feedback contexts.  (The
product quotient drops from 4 classes to 3 classes; verified by pair marking.)

## 2. Linear contextual rank (`linear_context.py`)

### Exact theorem for unrestricted dense replacements

For a finite field \(F\), \(T:V\to Y\), allowed input subspace \(U\le V\)
(spanning columns), and observed quotient \(W:Y\to Z\) (rows), define
\[
r(T\mid U,W)=\operatorname{rank}_F(W T|_U).
\]
Then
\[
\min\{\operatorname{rank}_F(S): W S u = W T u\ \forall u\in U\}
  = r(T\mid U,W)
\]
for **arbitrary dense matrices** \(S\).  Lower bound: \(W S|_U=(W)(S|_U)\)
has rank \(\le \operatorname{rank}(S)\).  Upper bound: factor
\(WT|_U=A B\) with \(A\) full column rank and lift \(A\) through a right
inverse of \(W\).  Bounded exhaustive GF(2) verification: all 16 \(2\times2\)
\(T\), 4 nonzero input subspaces, 4 observation maps = 256 cases; **0
mismatches**.  Status: proved (plus exact finite check).

### Failure under declared sparsity/allowed blocks

The theorem is **false** if \(S\) is restricted to a structured class.  Over
GF(2), take
\[
T=\begin{pmatrix}0&0\\1&1\end{pmatrix},\quad
U=\{(1,0),(0,1)\},\quad W=\begin{pmatrix}1&1\end{pmatrix}.
\]
Observed outputs are \((1),(1)\), so \(r(T\mid U,W)=1\) and the unrestricted
rank-1 replacement is \(S=T\).  Every matching **diagonal** allowed
\(S=\mathrm{diag}(a,b)\) requires \(a=b=1\), i.e. \(S=I\), rank 2.  Thus the
formula is a lower bound, not an exact structured cost; for CA/local allowed
blocks an explicit bridge/optimisation over allowed local maps is required.

### Comparison with observability, reachability, Hankel and Kalman ranks

For state-space systems \((A,B,C)\), horizon \(H\), we compared:
- \(T_H\): lower-block-Toeplitz finite-horizon transfer matrix with blocks
  \(C A^k B\);
- \(H_H\): block Hankel matrix \([C A^{i+j}B]_{i,j=0}^{H-1}\);
- observability stack \([C;CA;\ldots;CA^{H-1}]\);
- reachability \([B,AB,\ldots,A^{H-1}B]\);
- Kalman dimension \(\operatorname{rank}(O\cdot\mathrm{Reach})\).

Exact table (GF(2), and Q check where field-dependent):

| system | field | rank \(T_H\) | Hankel | obs | reach | Kalman dim |
|---|---|---:|---:|---:|---:|---:|
| \(A=1,B=1,C=1,H=3\) (integrator) | GF(2), Q | **3** | 1 | 1 | 1 | 1 |
| \(A=\mathrm{diag}(0,1), B=[1,1]^T, C=[1,1], H=2\) | GF(2) | **1** | 2 | 2 | 2 | 2 |
| same delayed system | Q | **2** | 2 | 2 | 2 | 2 |
| \(A=1,B=0,C=1,H=2\) autonomous | GF(2), Q | 0 | 0 | 1 | 0 | 0 |
| \(A=1,B=1,C=0,H=2\) unobserved | GF(2), Q | 0 | 0 | 0 | 1 | 0 |

Consequences:
1. \(r(T\mid U,W)\) is **not** state-space memory/minimal realisation
   dimension.  For the 1-state integrator at \(H=3\), dense transfer rank is 3
   while Hankel/observability/reachability/Kalman all give 1; memory stays 1.
   For the delayed GF(2) system, transfer rank is 1 while Hankel/Kalman
   dimension is 2.  Thus raw finite-horizon transfer rank can both overcount
   and undercount the Hankel/minimal-realisation notion.
2. The rank value depends on the field: the same delayed system has transfer
   rank 1 over GF(2) and 2 over Q.  Rank claims must state the field; modular
   or GF(2) evidence is not Q evidence.
3. Contextual rank also depends on declared \(U,W\) even with fixed system
   memory: integrator sweep gives ranks 3 (full/full), 1 (observe \(y_0\) only
   or input \(u_0\) only), 0 (zero input), while observability/reachability/
   Hankel/Kalman remain 1.
4. For nonlinear/tensor contexts the linear formula has no canonical
   transfer matrix.  In the verified gluing witness, the two blocks have
   identical party flattening ranks [2,2,2] and identical Gram charpolys but
   different exact 3-tangle (0 vs 32 raw; normalized 0 vs 1/2) and different
   four-party gluing cuts.  Flattening/linear rank alone is insufficient.

## 3. Rule 90 closed-vs-open coarse-graining (`coarse_grain.py`)

### Closed 3-ring

Rule 90 map on all 8 states: `(0,6,5,3,3,5,6,0)`.  Exact parity quotient
`P=(0,1,1,0,1,0,0,1)`, `G=(0,0)`, `h=(0,1)`; pointwise checks pass.

- Parity-observable proper exact quotients: **59**
  (`{2:1,3:7,4:13,5:19,6:13,7:6}`), matching lane 8.
- Site-0 observable proper exact quotients: **8**
  (`{4:1,5:2,6:3,7:2}`), min classes 4.
- State bits: 1 vs 3; table-bit cost exactly **12 vs 32** (G=2, P=8, h=2),
  saving 20 bits.  For c=5,6,7 total table cost exceeds the full table
  (44,48,52 vs 32), so smaller classes do not always mean cheaper total
  description.

**Trivialisation attacks on closed-ring cost:**
- Restricting initial set to the invariant even-parity subset
  `{0,3,5,6}` (reachable in the global parity-0 sector) gives **1 class,
  0 bits**.
- Observing only parity after \(k\ge1\) ring steps (instead of current
  parity) gives constant 0 for Rule 90, hence **1 class, 0 bits**.
- Single initial state 0 reaches fixed point `{0}`: 1 class, 0 bits.
- Thus the advertised 1-bit coarse-graining depends on the declared initial
  set and which time slice is observed; it is not an unconditional cost.

### Open block `w=3, h=1`

Outputs `(tL=x0,tR=x2,final y)` and boundary streams `u=(L,R)` with
\(y_0=x_1\oplus L, y_1=x_0\oplus x_2, y_2=x_1\oplus R\).

- Exhaustive 4140 partitions: **0** nontrivial exact input-aware quotients for
  full output and for traces-only; **15** for final-only, min **4** classes
  (`{4:1,5:4,6:6,7:4}`).
- Explicit failure pair: state `(x0,x1,x2)=(0,0,0)` (integer 0) and
  `(0,1,1)` (integer 6; lane-8 string "110").  Both have even parity.  With
  boundary `L=R=0`, endpoints are `(0,0)` vs `(0,1)` and final states are
  `000` vs `111`; no parity function can produce the endpoint trace.
- **No cheaper arbitrary replacement:** full output is injective from state
  at fixed boundary `u=0`, so all 8 states are distinguished in one step;
  traces-only pair-marking also gives 8 classes.  Exact minimal arbitrary
  transducer classes: full **8** (3 bits), traces **8** (3 bits), final-only
  **4** (2 bits, classes `{0,5},{1,4},{2,7},{3,6}` with signature
  `(x1, x0 xor x2)`).  Therefore the open obstruction is not an artifact of
  restricting to quotient partitions.
- Alternative initial-state attack: every singleton initial state reaches
  **all 8** states under the full boundary alphabet, so reachable-state
  restriction does not reduce the answer.  Under restricted boundary alphabet
  `{00,11}`, state 0 reaches only `{0,5}` (2 states) - a reachable-restriction
  effect of the restricted environment, not the full open context.
- **Interface-encoding attack:** coarsening the interface restores
  compression.  `final_parity` and `endpoint_parity` each have 28 proper
  quotients with min **2** classes; the unique c=2 partition is
  `(0,1,0,1,1,0,1,0)` (endpoint parity \(x_0\oplus x_2\)).  `final`,
  `final_endpoints`, `trace_xor_and_final` min 4; full and traces min none.
  Thus "closed coarse-graining disappears when opened" is specific to the
  full trace-preserving interface.
- **Periodic closure attack:** setting `L=x2, R=x0` makes the open-block step
  equal to the closed-ring step exactly for all 8 states, restoring the
  closed-ring parity quotient.  So the disappearance depends on the coupled
  boundary environment, not only on the block's internal rule.

## 4. Identical-cut-spectra gluing witness (`gluing.py`)

### Main witness reproduction

`T1=(0,0,1,1,1,1,0,2)`, `T2=(0,1,1,0,1,0,2,1)` in basis
`(000,001,010,011,100,101,110,111)`.
Both have all three party cuts rank **2**, norm² **8**, Gram charpoly
`lambda^2 - 8 lambda + 8`; both have identical full party summary.
Exact 3-tangle: T1 raw **0** (W class), T2 raw **32**, normalized **1/2**
(GHZ class); conventional tangle already separates them before gluing.

Gluing to parity neighbor \(N(C,D,E)=\delta_{C,D\oplus E}\) on **port C**
(block port 2): all single-party cuts and `pair_01` (`AB|DE`) match; cuts
`pair_02` (`AD|BE`) and `pair_03` (`AE|BD`) differ:

| cut | T1 | T2 |
|---|---|---|
| `pair_02` | rank 3, charpoly `[1,-16,64,-64,0]` | rank 4, charpoly `[1,-16,56,-64,16]` |
| `pair_03` | rank 3, same as above | rank 4, same as above |

Total composite norm² is 16 for both.  Copy neighbor \(N(C,D,E)=\delta_{E,C}\)
makes all seven declared cut signatures identical.

### Strongest new negative result: the gluing separation is port/frame-dependent

Gluing the **same** T1/T2 to the same parity neighbor on **port A (0)** or
**port B (1)** makes **all seven four-party cut signatures identical**
(single-party and pair cuts; exact ranks, norms, and Gram charpolys all
match), although the full composite tensors are not equal.  Party-permutation
checks confirm that gluing the original party C yields the two differing
pair cuts, whereas gluing original party A or B yields none.  Thus the
declared cut-profile witness is only a **port-declared** separation; arbitrary
port rebundling collapses its cut-profile difference.  Combined with the fact
that tangle already separates the blocks, this witness does not establish a
strong new invariant beyond conventional local SLOCC/boundary declarations.

### Support-4 local-frame collision

`F1=(0,1,1,1,1,0,0,0)`, `F2=(0,1,1,0,1,0,1,0)` share summary rank 2, norm² 4,
charpoly `lambda^2-4lambda+3`.  Exact integer matrices
`A0=[[1,-1],[1,1]]`, `A2=[[1,1],[-1,1]]` satisfy
\((A_0\otimes I\otimes A_2) F_1 = 2 F_2\) exactly.  With neighbor correction
\(A_2^{-T}=\begin{pmatrix}1/2&1/2\\-1/2&1/2\end{pmatrix}\) on the neighbor C
port, the mapped composite equals the \(A_0\)-local image of the original
composite exactly.  So this smaller collision is an interface-frame artifact,
not a non-frame counterexample.

### Minimal separation search (bounded exhaustive)

Over all 6560 nonzero tensors in `{0,1,2}^8`: 745 distinct party summaries,
744 collision classes; minimum total support among different-SLOCC-class
collisions is **5+5** (total L1 6+6, max amplitude 2), attained exactly by
T1/T2.  Collision classes by minimum support:
`{1:2,2:15,3:50,4:128,5:172,6:221,7:114,8:42}`.  Scope: finite amplitude
domain, 3 parties of dimension 2, genuine SLOCC class via local ranks and
3-tangle; not a claim over complex amplitudes or higher local dimensions.

## 5. Strongest negative result (adversarial verdict)

1. **Finite-state \(C(R\mid E)\) is standard restricted/observed automata
   minimisation.**  Every audited reduction is explained by input-alphabet
   restriction, output-observation coarsening, reachable-state restriction,
   or ordinary product minimisation.  The empty context forces 0 only in
   bits (state count 1); a full context recovers ordinary minimisation.
2. **Monotonicity is true only under nested open-loop/reachability
   hypotheses.**  Non-nested initial sets and feedback policies that use the
   refined observation break monotonicity (explicit witnesses).
3. **Linear contextual rank is exact only for dense unrestricted
   replacements.**  It fails under declared diagonal/local sparsity and is
   neither observability nor Hankel/minimal-state dimension; field matters.
4. **Rule-90 closed parity compression is not robust.**  It disappears under
   the trace-preserving open interface (8-state minimal arbitrary
   replacement), but cost is 0 bits on the even initial sector, on parity
   observations after one step, and under periodic closure; coarsening the
   interface restores a 2-class quotient.
5. **The identical-cut gluing witness is port- and frame-dependent.**  Gluing
   on port A or B hides all cut-profile differences; the smaller support-4
   collision is removed by an explicit local interface map; the remaining
   T1/T2 pair is already separated by the conventional 3-tangle (W vs GHZ).

## 6. Open risks and questions

- The feedback monotonicity counterexample uses a product-quotient definition
  of cost; if lane 1 defines feedback \(C(R\mid E)\) as a literal state-only
  quotient of \(R\) independent of product reachability, its hypotheses and
  counterexample need to be matched symbolically.
- The T1/T2 witness is an abstract three-party boundary tensor, not a CA
  rectangle; no CA-rectangle gluing witness with these exact cuts is claimed.
- The structured linear failure proves the formula fails under one natural
  allowed-block constraint (diagonal), but the intended allowed local/local-
  Clifford block class for CA contexts is not fixed by the brief; the general
  conclusion (lower bound only unless class is unrestricted) is what is
  certified.
- The gluing port dependence shows the declared cut-profile separation
  disappears under port rebundling; whether a stronger full-tensor invariant
  still separates T1/T2 composites on port A/B is outside the cut-profile
  program and was not claimed.
- No claim here extends to larger state spaces beyond the exhaustive finite
  domains listed; the exhaustive counts are finite certificates, not
  asymptotic results.
