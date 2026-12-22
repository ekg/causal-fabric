# Lane 1 — Finite-state contextual computational complexity \(C(R\mid E)\)

**Scope.** Round 3, lane 1: rigorous definitions and exact finite-state theory for a
finite deterministic Mealy region \(R\) coupled to a finite deterministic
environment \(E\). All computations in `experiments/contextual_theory/` are exact
integer/rational table computations; no floating point, SVD or approximate rank is
used. Status labels (`proved`, `independently reproduced`, `refuted`, ...) are in
`experiments/contextual_theory/claims.tsv`. The theorem proofs are below; the
checker and tests verify finite instances of every stated obligation.

## 1. Models, interface, initial and reachable sets

### 1.1 Region

A **region** is a finite deterministic Mealy machine

\[
R=(S,A,B,\delta,\lambda,S_0),
\]

with finite nonempty \(S\) (states), \(A\) (interface inputs), \(B\) (interface outputs),
nonempty initial set \(S_0\subseteq S\), and total maps
\(\delta:S\times A\to S\), \(\lambda:S\times A\to B\).

### 1.2 Environment

An **environment** is a finite deterministic transducer with a shared interface
and an external port:

\[
E=(Q,I,O,\eta,\omega,\nu,Q_0),
\]

where \(Q\) is finite, \(Q_0\subseteq Q\) nonempty, \(I\) is the external input
alphabet, \(O\) is the external observation alphabet, and

\[
\omega:Q\times I\to A,\qquad
\eta:Q\times I\times B\to Q,\qquad
\nu:Q\times I\times B\to O.
\]

Timing is strictly causal and deterministic. At a step from \((s,q)\) under
external input \(i\in I\):

1. the environment emits the interface input \(a=\omega(q,i)\) to \(R\);
2. \(R\) emits \(b=\lambda(s,a)\) and moves to \(s'=\delta(s,a)\);
3. the environment emits the external observation \(o=\nu(q,i,b)\) and moves to
   \(q'=\eta(q,i,b)\).

There is no zero-delay algebraic feedback loop inside a step; feedback is
through \(b\) between steps.

### 1.3 Coupled product

The **coupled product** \(M=R\otimes E\) is the deterministic Mealy machine

\[
M=(S\times Q,\ I,\ O,\ \Delta,\ \Lambda,\ S_0\times Q_0),
\]

where for \(x=(s,q)\) and \(i\in I\), writing \(a=\omega(q,i)\),
\(b=\lambda(s,a)\):

\[
\Delta(x,i)=(\delta(s,a),\ \eta(q,i,b)),\qquad
\Lambda(x,i)=\nu(q,i,b).
\]

`experiments/contextual_theory/model.py::couple` constructs this product and
validates both tables.

### 1.4 Reachable sets and residual behavior

For a Mealy machine \(M\) and horizon \(T\in\mathbb N\):

- \(L_0^M=\text{initial}(M)\), \(L_t^M=\{\Delta(x,i):x\in L_{t-1},i\in I\}\)
  (states reachable after **exactly** \(t\) external steps);
- \(\mathrm{Reach}_t^M=L_t^M\), \(\mathrm{Reach}_{\le T}^M=\bigcup_{t=0}^T L_t^M\);
- with \(T=\infty\), \(\mathrm{Reach}^M=\bigcup_{t\ge 0}L_t^M\).

For the coupled product \(M=R\otimes E\) we write
\(\mathrm{Reach}_t(R,E)\subseteq S\times Q\), and its projections

\[
\mathrm{Reach}^S_t(R,E)=\{s:\exists q,\ (s,q)\in\mathrm{Reach}_t(R,E)\},\qquad
\mathrm{Reach}^Q_t(R,E)=\{q:\exists s,\ (s,q)\in\mathrm{Reach}_t(R,E)\}.
\]

For a product state \((s,q)\) and remaining horizon \(h\in\mathbb N\cup\{\infty\}\),
the **residual external behavior** is the function

\[
B^h_E(s,q):\ I^{\le h}\to O^{\le h},
\qquad
w=i_0\cdots i_{k-1}
\ \longmapsto\
\Lambda(x_0,i_0)\Lambda(x_1,i_1)\cdots\Lambda(x_{k-1},i_{k-1}),
\]

where \(x_0=(s,q)\) and \(x_{r+1}=\Delta(x_r,i_r)\). For \(h=\infty\), \(B^\infty_E(s,q)\)
is the function on all finite external words \(I^*\). Equality of these
functions is the exact residual external behavior; for finite deterministic
Mealy machines, equality on all finite words is equivalent to equality on all
infinite external streams by determinacy/König's lemma.

**Residual equivalence of product states.**

\[
(s,q)\equiv_{E,h}(s',q')
\iff
B^h_E(s,q)=B^h_E(s',q'),
\]

and \(\equiv_{E,\infty}\) for \(h=\infty\). For finite \(h\), the residual is
represented exactly by the rooted \(I\)-ary output tree
(`model.py::horizon_signature`); for \(h=\infty\) it is represented by Mealy
partition refinement (`model.py::minimize_mealy`).

### 1.5 State-indexed contextual residual profiles

The brief asks to group reachable states of \(R\) (not pairs) by residual
behavior over environment states/traces. Define the **state-indexed contextual
residual profile**:

- infinite/reachable mode:
  \[
  \pi_{E,\infty}(s)=\bigl([(s,q)]_{\equiv_{E,\infty}}\bigr)_{q\in Q_\infty},
  \qquad Q_\infty=\mathrm{Reach}^Q(R,E),
  \]
  for \(s\in S_\infty=\mathrm{Reach}^S(R,E)\);
- finite-horizon mode at layer \(t=0,\dots,T\) with remaining horizon \(h=T-t\):
  \[
  \pi_{E,t,T}(s)=\bigl(B^{T-t}_E(s,q)\bigr)_{q\in Q_t},
  \qquad Q_t=\mathrm{Reach}^Q_t(R,E),
  \]
  for \(s\in S_t=\mathrm{Reach}^S_t(R,E)\). At \(t=T\) all profiles are the
  empty tuple (no outputs remain).

Let \(N^{\mathrm{res}}_{E,t,T}\) be the number of distinct profiles at layer \(t\).
The free-clock **state-profile residual complexity** is
\(\lceil\log_2 \max_t N^{\mathrm{res}}_{E,t,T}\rceil\) (or the infinite analogue).

**Important warning proved below.** The profile tuple evaluates cross
pairings \((s,q)\) even when \((s,q)\) is not jointly reachable, and it does not
model the fact that the environment state \(q\) itself can carry memory. Thus
\(N^{\mathrm{res}}\) is a canonical invariant/upper quotient quantity, **not** in
general the exact minimum over arbitrary replacements \(R'\). The exact
minimum is defined next; its finite-horizon product theorem is exact, and
counterexamples show the gap.

## 2. Cost conventions and replacement classes

### 2.1 Free clock/layer convention (finite horizon)

A **layered (clocked) transducer** of horizon \(T\) with external alphabets
\(X,Y\) has finite layer state sets \(U_0,\dots,U_T\), initial set
\(U_0^{\mathrm{init}}\subseteq U_0\), and for \(t<T\) total maps
\(\delta_t:U_t\times X\to U_{t+1}\), \(\lambda_t:U_t\times X\to Y\)
(`model.py::LayeredTransducer`).

When \(R'\) is a layered replacement of \(R\) coupled to \(E\), its **coupled
reachable layer count** \(n_t\) is the number of distinct states \(u\in U_t\)
appearing in reachable triples \((u,q)\) from the declared initial sets under
all external input words of length \(t\) (`model.py::layered_replacement_coupled_counts`).

Cost units reported separately (never conflated):

- **persistent bits** (the lane's stated state-count bit cost under free
  clock/layer transitions):
  \[
  b_T(R'\mid E)=\left\lceil\log_2\max_{0\le t\le T} n_t\right\rceil,
  \qquad \text{with } \max n_t=1\Rightarrow b_T=0;
  \]
- **table states**: \(\sum_{t=0}^T n_t\) (also reported);
- **stationary** (clock-free) replacement \(R'\): single state set; cost is
  \(\lceil\log_2 n\rceil\) where \(n\) is the number of \(R'\) states reachable
  in the coupled product; table size is the full table, separate.

The terminal layer \(T\) has no remaining outputs; the residual construction
uses a single terminal sink there. Including it adds \(1\) to the sum but does
not change persistent bits. `T=0` is degenerate: no external outputs are
tested, so every replacement has cost \(0\) bits.

Free clock/layer transitions matter. On the canonical fixture at \(T=2\) the
stationary ordinary minimum is 2 bits but the layered contextual cost is 1
bit; on the feedback-parity example the infinite stationary cost is 1 bit
while every finite layered horizon is 0 bits because the closed loop has a
single deterministic trajectory and the clock can hard-code the phase.

### 2.2 Quotients of \(R\)

A **stationary Mealy quotient** of \(R\) is a Mealy machine \(R'=(S',A,B,\delta',\lambda',S_0')\)
with a surjective map \(\pi:S\to S'\) (on reachable/declared states as
appropriate) such that for all \(s\in S,a\in A\):

\[
\lambda(s,a)=\lambda'(\pi(s),a),\qquad
\pi(\delta(s,a))=\delta'(\pi(s),a),
\]

and initial states map into \(S_0'\). It preserves \(R\)'s full interface
behavior in **every** environment: for every \(E\) and external input word the
interface output trace \(b_t\) is identical, hence so is the environment state
trajectory and external output trace.

A **layered quotient** of \(R\) of horizon \(T\) is a family of maps
\(\pi_t:S\to U_t\) (or on the relevant horizon closure) with
\[
\lambda(s,a)=\lambda_t(\pi_t(s),a),\qquad
\pi_{t+1}(\delta(s,a))=\delta_t(\pi_t(s),a)
\quad (t<T,\ a\in A).
\]
In this lane \(C^{\mathrm{quot}}\) uses the minimal full stationary quotient of
\(R\) (reachable from initial under all interface inputs), with cost counted
by the quotient states reachable in the coupled product with \(E\)
(`model.py::enumerate_mealy_quotients`, `minimal_quotient_cost`). Quotients
preserve unused interface behavior too; this is deliberately stricter than
being valid only in \(E\).

### 2.3 Arbitrary replacements with the same interface

An **arbitrary replacement** of \(R\) in \(E\) is a deterministic Mealy machine
\(R'=(S',A,B,\delta',\lambda',S_0')\) (same interface alphabets \(A,B\), not
required to be a homomorphic image or even related to \(S\)) together with an
initial map \(\rho_0:S_0\to S_0'\).

- **Stationary validity** in \(E\) (finite horizon \(T\) or infinite/reachable):
  for every \(s_0\in S_0\), \(q_0\in Q_0\), and every external input word
  \(w\in I^{\le T}\) (or \(I^*\)),
  \[
  \Lambda_{R'\otimes E}((\rho_0(s_0),q_0),w)
  =
  \Lambda_{R\otimes E}((s_0,q_0),w).
  \]
  (`model.py::check_stationary_replacement`.)
- **Layered validity** replaces \(R'\) by a layered transducer with initial map
  \(\rho_0:S_0\to U_0\); the same pointwise external-output equality is
  required (`model.py::check_layered_replacement_in_environment`).

Note that validity compares external observations only; internal interface
outputs \(b\) may differ from \(R\)'s outputs if the environment ignores or
coarsens them, provided the environment trajectory and external observations
still match. This is exactly why arbitrary replacements can be strictly
smaller than quotients.

**Definitions of contextual complexity used in this lane.**
For a fixed mode (finite horizon \(T\) with free clock, or infinite/stationary):

\[
C(R\mid E)=\min_{\text{arbitrary }R'\text{ valid in }E} b(R'\mid E)
\qquad\text{(the operational definition)},
\]
\[
C^{\mathrm{quot}}(R\mid E)=\min_{\text{Mealy quotients }R'\text{ valid in }E} b(R'\mid E),
\qquad
C^{\mathrm{res}}(R\mid E)=\left\lceil\log_2\max_t N^{\mathrm{res}}_{E,t,T}\right\rceil
\]
(with the infinite analogue for \(C^{\mathrm{res}}\)). When the mode/horizon is
not clear we write \(C_T\), \(C_\infty\), \(C^{\mathrm{quot}}_T\), etc.

## 3. Theorems and proofs

### Theorem 1 (finite-horizon product residual minimality; exact, any deterministic E)

Let \(M=R\otimes E\) with external alphabets \(I,O\), horizon \(T\ge0\). For
\(0\le t\le T\), let \(L_t^M\) be states reachable after exactly \(t\) external
steps, and let \(\sim_{T,t}\) be equality of \(B^{T-t}_M\) on \(L_t^M\) (for
\(t=T\), all states have empty remaining behavior, so there is one class if
\(L_T^M\ne\varnothing\)). Let \(N_t\) be the number of classes.

Then:

1. The layered residual transducer \(\widehat M_T\) whose layer-\(t\) states are
   the classes of \(L_t^M/\sim_{T,t}\) (and whose layer-\(T\) state is one
   terminal sink) is valid for \(M\) on all external input words of length
   \(\le T\), i.e. it reproduces \(M\)'s external output words from every
   initial state.
2. Any layered deterministic Mealy realization \(M'\) of \(M\)'s \(T\)-step
   external behavior from the initial set has at least \(N_t\) reachable states
   at layer \(t\), for every \(t\le T\). Hence the minimal layered state vector
   is exactly \((N_0,\dots,N_T)\), the minimal persistent-bit cost is
   \(\lceil\log_2\max_t N_t\rceil\), and the minimal table state count is
   \(\sum_t N_t\).

**Proof of construction.** Define the successor class of a class \([x]_{T,t}\)
on external input \(i\) to be \([x\cdot i]_{T,t+1}\). If \(x\sim_{T,t}x'\), then
\(B^{T-t}_M(x)=B^{T-t}_M(x')\), so (a) their first outputs on every \(i\in I\)
coincide, and (b) the child subtrees \(B^{T-t-1}_M(x\cdot i)\) and
\(B^{T-t-1}_M(x'\cdot i)\) are equal for each \(i\). Thus output and successor
class are well-defined; induction on remaining horizon gives exact reproduction.
(Implementation: `model.py::layered_residual_realization`; exact validity check
`check_layered_equivalence`; exact separating-suffix certificates
`verify_layered_minimality_certificate`.)

**Proof of lower bound.** Let \(M'\) be any valid layered realization with
initial map \(\phi_0:\mathrm{initial}(M)\to U_0\). For every reachable state
\(x\in L_t^M\), choose an initial state \(x_0\) and external word \(w\) of
length \(t\) reaching \(x\), and let \(u(x)\in U_t\) be the state reached in
\(M'\) from \(\phi_0(x_0)\) under \(w\). Suppose two states \(x,x'\in L_t^M\) with
\(B^{T-t}_M(x)\ne B^{T-t}_M(x')\) mapped to the same \(u\in U_t\). Both \(x\)
and \(x'\) are reachable at layer \(t\), so for a distinguishing continuation
\(v\in I^{\le T-t}\), validity along the words \(w v\) and \(w' v\) forces
\(M'\) from \(u\) on \(v\) to emit both \(B^{T-t}_M(x)(v)\) and
\(B^{T-t}_M(x')(v)\), a contradiction. Hence distinct residual classes at
layer \(t\) require distinct states \(u(x)\in U_t\). ∎

### Theorem 2 (stationary/infinite product minimality)

For a finite deterministic Mealy machine \(M\) with initial set, the number of
Mealy equivalence classes of reachable states under
\[
x\equiv_M y \iff \forall w\in I^*,\ \text{output word from }x\text{ on }w
=\text{ output word from }y\text{ on }w
\]
is the exact minimum number of states of a stationary deterministic Mealy
machine realizing \(M\) from its initial behavior set; the quotient is attained
by partition refinement. This is the classical Mealy/Myhill–Nerode theorem and
is implemented exactly by `model.py::minimize_mealy`; the lower-bound proof is
the same reachable-word argument as Theorem 1 with infinite continuation
(if two states of different residual behavior map to one replacement state, a
finite distinguishing word contradicts validity). The certified comparison
uses `check_machine_equivalence` (exact pair BFS for all finite words) and
`minimize_mealy`. Exact finite verification is in the checker for the
canonical fixture and counterexamples.

### Theorem 3 (relation between state profiles, quotients and fixed-q lower bounds)

Let \(E\) be any finite deterministic environment.

1. **Profile vs quotient.** For every full Mealy quotient \(R'\) of \(R\) and
   every layered quotient of \(R\), any two \(R\)-states in the same quotient
   class have identical state-indexed contextual profiles at every layer (and
   in the infinite/reachable mode). Therefore
   \[
   N^{\mathrm{res}}_{E,t,T}\le n^{\mathrm{quot}}_t
   \quad\text{(reachable quotient states at layer \(t\))},
   \qquad
   C^{\mathrm{res}}\le C^{\mathrm{quot}},
   \]
   and every quotient is an arbitrary replacement, so
   \[
   C(R\mid E)\le C^{\mathrm{quot}}(R\mid E)
   \]
   in both finite-horizon layered and stationary modes.
2. **Fixed-q residual lower bound (feedback-free environments).** Suppose
   \(\eta(q,i,b)=\eta_0(q,i)\) does not depend on \(b\) (feedback-free). For
   finite horizon \(T\) and layer \(t\), define
   \[
   M_{t,T}=\max_{q\in \mathrm{Reach}^Q_t(R,E)}
   \left|\left\{B^{T-t}_E(s,q): (s,q)\in\mathrm{Reach}_t(R,E)\right\}\right|.
   \]
   Then every layered replacement \(R'\) valid in \(E\) has at least
   \(M_{t,T}\) reachable states at layer \(t\). In the infinite/stationary
   setting, define
   \[
   M_\infty=\max_{q\in \mathrm{Reach}^Q(R,E)}
   \left|\left\{B^\infty_E(s,q):(s,q)\in\mathrm{Reach}(R,E)\right\}\right|;
   \]
   every stationary replacement has at least \(M_\infty\) states.

**Proof of (1).** A quotient preserves \(\lambda(s,a)\) for all interface
inputs \(a\) and maps \(\delta(s,a)\) into the same quotient class for states
in the same class. Given the same environment state \(q\) and external input
word, the interface output trace \(b_t\) is identical by induction, so the
environment state trajectory and external observations are identical for all
pairings. Thus profiles agree. Inclusion of the replacement sets gives the
\(C\le C^{\mathrm{quot}}\) inequality. (At layer \(t\), quotient states
reachable in the coupled product correspond to quotient classes containing at
least one reachable \(R\)-state, because the \(b\)-trace is preserved, so the
coupled reachability counts agree.)

**Proof of (2).** Let \(R'\) be a valid layered replacement with initial map
\(\rho_0\). Fix \(q\in\mathrm{Reach}^Q_t(R,E)\). Each pair \((s,q)\in\mathrm{Reach}_t(R,E)\)
is reached by some initial pair \((s_0,q_0)\) and external word \(w\) of length
\(t\). Because \(\eta\) is independent of \(b\), the environment state at time
\(t\) under the same external word \(w\) depends only on \((q_0,w)\), not on
whether the region is \(R\) or \(R'\), and equals \(q\). Thus in
\(R'\otimes E\) from \((\rho_0(s_0),q_0)\) under \(w\), some layer-\(t\) state
\(u\) is reached together with the same \(q\). If two such pairs with different
residuals \(B^{T-t}_E(s,q)\ne B^{T-t}_E(s',q)\) mapped to the same \(u\), then
from \((u,q)\) in \(R'\otimes E\) a distinguishing external continuation would
have to produce two different external output words; validity contradicts it.
Hence distinct residuals for fixed \(q\) require distinct \(R'\)-states at
layer \(t\). Taking the maximum over reachable \(q\) gives the bound. The
stationary/infinite proof is identical using a distinguishing finite word. ∎

**Why the feedback-free hypothesis is needed.** In a feedback environment,
\(\eta\) depends on the region output \(b\); a replacement may emit different
\(b\) values and therefore reach a different environment state with the same
\(R'\)-state, so the fixed-q lower-bound argument does not go through. The
toggle/offload counterexample below exploits exactly this: the one-state
replacement is valid in a 2-state environment whose phase carries memory, and
its R-state profile count is 1 bit while the exact arbitrary minimum is 0 bits.

### Theorem 4 (singleton-state environment exactness)

If \(E\) has a single state \(Q=\{q_0\}\) and \(Q_0=\{q_0\}\), then for both the
finite-horizon layered mode and the infinite stationary mode:

\[
C(R\mid E)=C^{\mathrm{res}}(R\mid E)
=\left\lceil\log_2\max_t N_t\right\rceil
\]

where \(N_t\) are the product layered residual class counts of Theorem 1 (and
in the infinite mode \(N\) is the product Mealy class count). In particular,
the product layered residual construction can be converted to an explicit
layered/stationary replacement \(R'\) with the same state counts, and the
product lower bound applies to every \(R'\).

**Proof.** Because \(Q\) has one state, \(R'\otimes E\) has state space
\(S'\times\{q_0\}\), isomorphic to \(S'\); validity in \(E\) is exactly validity
of \(R'\) as a realization of the product external behavior, so the lower bound
is Theorem 1/2. For the upper construction, take the product residual classes
(Theorem 1) as states of \(R'\). For a class \(C\) and interface input
\(a\in A\), pick a reachable representative product state \((s,q_0)\in C\).
If some external \(i\in I\) has \(\omega(q_0,i)=a\), choose
\(\lambda'_t(C,a)=\lambda(s,a)\) and send \(C\) on \(a\) to the residual class
of \((\delta(s,a),q_0)\) (the successor product state; \(q_0\) is the only
environment state). For an unemitted interface input choose any total extension
(e.g. representative's output and a fixed class). The external output for every
\(i\) with \(\omega(q_0,i)=a\) is \(\nu(q_0,i,\lambda(s,a))\), which is exactly
the product output; residual tree equality makes this independent of the
representative and of the chosen \(i\), and makes the successor class
well-defined. For a stationary replacement the same construction works with
Mealy residual classes. `model.py::replacement_from_singleton_state_quotient`
implements the stationary case and is verified on the canonical parity, full,
empty, nonlinear, and restricted-input fixtures. ∎

**Remark.** A singleton environment does not imply a quotient of \(R\) is
optimal: the canonical parity fixture has \(C=1\) bit, \(C^{\mathrm{res}}=1\) bit,
but \(C^{\mathrm{quot}}=2\) bits. The replacement is not a homomorphic image of
\(R\).

### Theorem 5 (empty-context and fully-distinguishing-context sanity limits)

1. **Empty context.** Let \(E_{\mathrm{empty}}\) observe nothing, i.e.
   \(\nu(q,i,b)=o_*\) is constant (equivalently \(O\) is a singleton), and let
   its interface inputs and transitions be arbitrary (in particular fixed).
   Then for every finite \(R\) and every mode,
   \[
   C(R\mid E_{\mathrm{empty}})=C^{\mathrm{res}}(R\mid E_{\mathrm{empty}})=0
   \qquad\text{bits.}
   \]
   A one-state replacement (with any total output map and self-loops) makes all
   external observations constant and is valid. The residual profile has one
   class, since all external output words are the constant word. (A quotient
   \(C^{\mathrm{quot}}\) may be \(>0\): on the canonical fixture with fixed
   input \(1\), the full-interface quotient still reaches all four states, so
   \(C^{\mathrm{quot}}=2\) bits while \(C=0\).)
2. **Fully distinguishing context.** Let
   \(E_{\mathrm{full}}=(Q=\{q_*\},I=A,O=B,\omega(q_*,i)=i,
   \eta(q_*,i,b)=q_*,\nu(q_*,i,b)=b,Q_0=\{q_*\})\). Then in every mode
   \[
   C(R\mid E_{\mathrm{full}})
   =C^{\mathrm{quot}}(R\mid E_{\mathrm{full}})
   =C^{\mathrm{res}}(R\mid E_{\mathrm{full}})
   =\left\lceil\log_2 n_{\min}(R)\right\rceil,
   \]
   where \(n_{\min}(R)\) is the number of Mealy equivalence classes of states
   reachable from \(S_0\) under \(A^*\). The product with \(E_{\mathrm{full}}\)
   is isomorphic to \(R\); Theorem 2 gives the lower bound and the ordinary
   Mealy quotient attains it. For finite horizon \(T\), the analogous statement
   holds with the ordinary layered \(T\)-residual partition of \(R\).
   The canonical fixture verifies \(4\) states / \(2\) bits in the infinite mode
   and exact layered counts in horizons \(T=1,2,3\) (Table in §4).

### Theorem 6 (when a quotient is optimal)

Let \(E\) be feedback-free (\(\eta(q,i,b)=\eta_0(q,i)\)), **interface-complete**
(\(\forall q\in Q,\forall a\in A\ \exists i\in I:\ \omega(q,i)=a\)) and
**output-faithful** (\(\forall q\in Q,i\in I\), the map
\(b\mapsto\nu(q,i,b)\) is injective). Then for every nonempty \(Q_0\subseteq Q\)
and in both finite-horizon layered and infinite/stationary modes:

1. a replacement \(R'\) is valid in \(E\) iff it is valid in the full context
   \(E_{\mathrm{full}}\);
2. hence
   \[
   C(R\mid E)=C^{\mathrm{quot}}(R\mid E)=C^{\mathrm{res}}(R\mid E)
   =\left\lceil\log_2 n_{\min}(R)\right\rceil
   \]
   (with the ordinary truncated residual partition for finite horizon);
3. the ordinary minimal Mealy quotient of \(R\) is optimal among all arbitrary
   replacements.

**Proof.** Fix \(q_0\in Q_0\). Given any interface input sequence
\(a_0,\dots,a_{T-1}\in A^T\), recursively use interface-completeness to pick
\(i_t\in I\) with \(\omega(q_t,i_t)=a_t\); feedback-freeness gives
\(q_{t+1}=\eta_0(q_t,i_t)\), independent of \(R\)'s outputs. Thus every
\(A\)-word is testable from \(q_0\) by some external \(I\)-word. Because
\(\nu\) is injective in \(b\), equality of external observation words along
that \(I\)-word forces equality of the interface output words \(b_0\dots b_{T-1}\)
for \(R\) and \(R'\). Hence validity in \(E\) implies full-interface validity
on all \(A\)-words. Conversely, if \(R'\) is full-interface equivalent, then
for any \(q_0\in Q_0\) and external word \(i_0\dots\), feedback-freeness gives
the same environment state trajectory for \(R\) and \(R'\) (independent of
\(b\)); both receive the same interface inputs \(a_t\); full equivalence gives
the same \(b_t\); injectivity is not even needed for this direction because
\(\nu(q_t,i_t,b_t)\) is directly equal. Thus the validity sets coincide with
the full-context validity set. Theorem 5(2) then gives the cost equality and
quotient optimality. ∎

**Conditions are not necessary.** The full context satisfies them, and the
canonical parity context fails output-faithfulness (parity is not injective),
giving \(C=1<2=C^{\mathrm{quot}}\). The toggle environment fails
interface-completeness (from a given environment state only one interface
input can be emitted) and gives \(C=0<1=C^{\mathrm{quot}}\). The feedback
parity environment fails feedback-freeness while still being a strict
monotonicity example.

### Theorem 7 (monotonicity under environment refinement)

Define \(E_1\preceq E_2\) (read: \(E_2\) exposes at least as much as \(E_1\))
if there exist:

- an **injective** input embedding \(\iota:I_1\to I_2\);
- a total output decoding map \(d:O_2\to O_1\);
- a relation \(\sigma\subseteq Q_1\times Q_2\) that is total on \(Q_1\)
  (\(\forall q_1\in Q_1\ \exists q_2\in Q_2:(q_1,q_2)\in\sigma\)) and covers
  initial states (\(\forall q_{1,0}\in Q_{1,0}\ \exists q_{2,0}\in Q_{2,0}:
  (q_{1,0},q_{2,0})\in\sigma\));
- for every \((q_1,q_2)\in\sigma\), \(i_1\in I_1\) (with \(i_2=\iota(i_1)\)),
  and \(b\in B\):
  \[
  \omega_1(q_1,i_1)=\omega_2(q_2,i_2),\qquad
  d(\nu_2(q_2,i_2,b))=\nu_1(q_1,i_1,b),\qquad
  (\eta_1(q_1,i_1,b),\eta_2(q_2,i_2,b))\in\sigma.
  \]

Then:

1. every stationary/layered replacement \(R'\) valid in \(E_2\) is valid in
   \(E_1\), for both finite horizon and infinite modes;
2. consequently \(C(R\mid E_1)\le C(R\mid E_2)\) (also
   \(C^{\mathrm{quot}}(R\mid E_1)\le C^{\mathrm{quot}}(R\mid E_2)\) when cost
   is counted by coupled-reachable quotient states);
3. state-profile class counts are monotone:
   \(N^{\mathrm{res}}_{E_1,t,T}\le N^{\mathrm{res}}_{E_2,t,T}\) at every layer,
   and \(N^{\mathrm{res}}_{E_1,\infty}\le N^{\mathrm{res}}_{E_2,\infty}\);
   hence \(C^{\mathrm{res}}(R\mid E_1)\le C^{\mathrm{res}}(R\mid E_2)\).

**Proof of (1).** Fix \(s_0\in S_0\), \(q_{1,0}\in Q_{1,0}\), and an external
input word \(w_1=i_{1,0}\dots i_{1,k-1}\) of length \(k\le T\) (or arbitrary in
the infinite mode). Choose \(q_{2,0}\in Q_{2,0}\) with
\((q_{1,0},q_{2,0})\in\sigma\), and let \(w_2=\iota(w_1)\). Validity of \(R'\)
in \(E_2\) says that \(R\otimes E_2\) and \(R'\otimes E_2\), started from the
common environment state \(q_{2,0}\) and the corresponding region states
\(s_0,\rho_0(s_0)\), produce the same external output word on \(w_2\). For each
of the two region trajectories \(X\in\{R,R'\}\), induction on \(t\) using the
simulation condition gives a paired \(E_1\)-trajectory state \(q_{1,t}\) with
\((q_{1,t},q_{2,t})\in\sigma\); at every step \(\omega_1=\omega_2\) so both
environments emit the same interface input to \(X\), and
\(d(\nu_2(\cdot,\cdot,b))=\nu_1(\cdot,\cdot,b)\) for the actual output \(b\).
Thus the \(E_1\) output word for \(X\) is the \(d\)-image of its \(E_2\) output
word; equality of the two \(E_2\) words implies equality of the two \(E_1\)
words. Since this holds for all \(s_0,q_{1,0},w_1\), \(R'\) is valid in \(E_1\).
The **injectivity** of \(\iota\) is what lets the same external word \(w_2\)
serve both region trajectories even when feedback makes their outputs (and
environment states) diverge; without it, a per-trajectory choice of lift could
not be combined into one external input word.

**Proof of (2).** Valid replacements in \(E_2\) form a subset of those in
\(E_1\); minimum cost over a superset is no larger. (For quotients: a quotient
is valid in every context; under the simulation each external word reaching a
quotient state in \(E_1\) lifts to one reaching the same quotient state in
\(E_2\), so coupled-reachable quotient counts are monotone.)

**Proof of (3).** For any \(q_1\in Q_1\) choose \(q_2\in Q_2\) with
\((q_1,q_2)\in\sigma\). For every region state \(s\) and external word \(w_1\),
the simulation gives
\[
B^{h}_{E_1}(s,q_1)(w_1)
=d\bigl(B^{h}_{E_2}(s,q_2)(\iota(w_1))\bigr)
\]
(componentwise on output words), for \(h\le T\) or \(h=\infty\). If two states
\(s,s'\) have equal \(E_2\)-profiles on all \(q_2\in Q_2\), then in particular
their \(E_2\) residual behavior at the related \(q_2\) agrees for all words
\(\iota(w_1)\); decoding by \(d\) gives equality of \(E_1\) residuals at every
\(q_1\). Also, reachable \(E_1\) environment states lift to reachable \(E_2\)
states under the same external word, so the \(E_1\) layer-\(t\) profile tuple
is a function of the \(E_2\) profile tuple. Hence the \(E_2\) profile partition
refines the \(E_1\) profile partition. ∎

**Finite verification.** The checker tests the six canonical environments
(empty fixed 0/1, fixed-input observe 0/1, canonical parity, full), records all
refinement witnesses, verifies no profile-bit monotonicity violation for
horizons \(T=1,2,3\) and infinite, and verifies validity inclusion for
constructive replacements (`results.json` key
`environments_monotonicity`). The order is sufficient, not claimed complete:
two environments can have ordered costs without a witness of this shape.

### Theorem 8 (composition/submultiplicativity inequality)

Let \(R_1,R_2\) be regions with disjoint interfaces \(A_1,B_1\) and \(A_2,B_2\),
and \(E_1,E_2\) environments for them. Let \(R_1\times R_2\) be the synchronous
product region (inputs \(A_1\times A_2\), outputs \(B_1\times B_2\),
componentwise transition/output), and let \(E_1\times E_2\) be the factored
environment with external inputs \(I_1\times I_2\), observations
\(O_1\times O_2\), states \(Q_1\times Q_2\), componentwise \(\omega,\eta,\nu\).
Then for both finite-horizon layered and infinite stationary modes:

\[
C(R_1\times R_2\mid E_1\times E_2)
\le C(R_1\mid E_1)+C(R_2\mid E_2)
\quad\text{(bits)},
\]
and at the state-count level (before taking ceilings),
\[
n(R_1\times R_2\mid E_1\times E_2)\le n(R_1\mid E_1)\,n(R_2\mid E_2).
\]
The same inequalities hold for \(C^{\mathrm{res}}\) (profile class count of
the product is at most the product of component profile class counts), and for
\(C^{\mathrm{quot}}\) (product of quotient machines is a quotient of the
product region).

**Proof.** Let \(R'_1,R'_2\) be valid replacements attaining (or approaching)
the component optima with coupled-reachable state counts \(n_1,n_2\) (and layer
counts \(n_{1,t},n_{2,t}\) in the layered case). Define \(R'=R'_1\times R'_2\)
with product initial map. The coupled system
\((R_1\times R_2)\otimes(E_1\times E_2)\) is isomorphic to
\((R_1\otimes E_1)\times(R_2\otimes E_2)\), and validity holds componentwise
for every external word \((w_1,w_2)\in(I_1\times I_2)^{\le T}\): projections
of the word are words for the components, whose outputs match by component
validity, so the product external outputs match. The product replacement has
at most \(n_1 n_2\) coupled-reachable states (and at layer \(t\) at most
\(n_{1,t}n_{2,t}\)). Since
\[
\left\lceil\log_2 n_1n_2\right\rceil
\le \left\lceil\log_2 n_1\right\rceil+
  \left\lceil\log_2 n_2\right\rceil
\]
for positive integers (and layerwise the same bound with maxima), the bit
inequality follows. For profiles: equality of component profile tuples at
\((q_1,q_2)\) is equality of the component residual behaviors, so distinct
product profiles inject into pairs of component profiles. ∎

**Finite verification.** Canonical parity region \(R_1\) (2-state replacement,
1 bit) and feedback-parity region \(R_2\) in its full context (2-state
replacement, 1 bit) have product replacement \(4\) states/2 bits valid in
\(E_1\times E_2\); product profile has 4 classes/2 bits and paired lower bound
2 bits, so the inequality is tight here
(`results.json` `composition`; test
`test_composition_submultiplicativity_exact_product_replacement`). No claim is
made for serial composition or for non-factored coupling.

### Theorem 9 (feedback inequality)

Feedback is a special case of Theorem 7: if \(E_{\mathrm{ol}}\) is feedback-free
and \(E_{\mathrm{fb}}\) simulates it in the refinement order (for instance
\(E_{\mathrm{fb}}\) has an open-loop mode ignoring \(b\), or \(E_{\mathrm{ol}}\)
is an observation coarsening of \(E_{\mathrm{fb}}\)), then

\[
C(R\mid E_{\mathrm{ol}})\le C(R\mid E_{\mathrm{fb}}).
\]

Thus closing a feedback channel cannot decrease the required R-state cost
under the stated refinement hypotheses. Strictness/mode separation is shown by
the feedback parity fixture: \(R_{\mathrm{fp}}\) is 2-state toggling with
output \(b=s\), input \(a=0\). Let \(E_{\mathrm{empty}}\) observe nothing and
emit \(a=0\), while \(E_{\mathrm{fb}}\) has states \(q\in\{0,1\}\), emits
\(a=0\), updates \(q'=q\oplus b\), and observes \(q\). Then
\(E_{\mathrm{empty}}\preceq E_{\mathrm{fb}}\) (input identity, output
decoding constant \(0\), simulation relation all pairs). Under
\(E_{\mathrm{empty}}\), any one-state replacement is valid (cost \(0\) bits).
Under \(E_{\mathrm{fb}}\), exhaustively checking both one-state output maps
\(\lambda'(0)\in\{0,1\}\) shows neither matches the external trace
\(0,0,1,1,0,0,1,1,\dots\), while \(R\) itself (2 states) is valid; hence the
stationary/infinite cost is exactly \(1\) bit. Therefore
\(0<1\) strictly. For every free-clock finite horizon on this deterministic
closed loop, however, there is only one reachable pair at each layer, so the
layered cost is \(0\) bits; the strict inequality is a stationary/reachable
statement, not a free-clock finite-horizon one. This is a cost-convention
distinction, not a contradiction.

### Theorem 10 (linear/affine bridge and exact rank statement)

Consider an affine Mealy machine over \(\mathrm{GF}(2)\):
\(x'=Ax+Ba+c\), \(y=Cx+Da+d\), with state \(x\in\mathrm{GF}(2)^n\), input
\(a\in\mathrm{GF}(2)^m\), output \(y\in\mathrm{GF}(2)^p\), and a linear
observation map \(P\) of rank \(k\). Let \(E\) be a feedback-free open-loop
context with a single state that emits interface inputs from an **input
subspace** \(U\subseteq \mathrm{GF}(2)^m\) and observes \(P y\) (with all
external input words allowed). For a single initial state \(x_0\), the
reachable state set is an affine subspace \(x_0+V\), where
\(V=\mathrm{span}\{A^j B u: j\ge0,u\in U\}\). The difference between two
trajectories under the same input word evolves by \(A\), so the output
difference at step \(t\) is \(P C A^t(x-x')\). Two reachable states are
contextually equivalent iff
\[
P C A^t (x-x')=0 \quad\forall t\ge0
\quad\Longleftrightarrow\quad
P C A^t (x-x')=0 \quad (t=0,\dots,n-1)
\]
by Cayley–Hamilton. Let \(r=\operatorname{rank}(O_P|_V)\), where
\(O_P\) is the stacked matrix of rows \(P C A^t\), \(t=0,\dots,n-1\).
Then equivalence classes on \(x_0+V\) are cosets of
\(V\cap\ker O_P\), so
\[
\#\text{classes}=2^{\dim V-r}=2^{r},
\qquad
C^{\mathrm{res}}=C=r
\quad\text{bits}
\]
when the reachable set is affine and the observation is linear (the singleton
state environment makes Theorem 4 apply; `linear.py::linear_context_states_equivalence`
computes both exact minimization and \(r\), and the canonical parity fixture
verifies exact \(2=2^1\)). The full Mealy quotient cost
\(C^{\mathrm{quot}}\) can be larger when \(P\) is not output-faithful:
on the canonical parity fixture \(C=C^{\mathrm{res}}=1\) bit while
\(C^{\mathrm{quot}}=2\) bits.

**Where this exact rank statement fails.**

- **Allowed input set not a subspace.** If the allowed interface inputs form
  only a subset, the reachable set need not be affine. The fixture
  `R_non_subspace` with allowed input \(\{1\}\) reaches exactly \(3\) states;
  exact contextual classes are \(3\) (2 bits) while the linear difference-span
  rank gives \(r=2\) and would predict \(2^2=4\) states
  (`results.json` `counterexamples.linear_context_examples`). The bit ceiling
  can still coincide with \(\lceil\log_2 3\rceil=2\); the exact state count
  differs.
- **Restricted inputs vs uncontextual rank.** `R_restricted` with allowed
  input \(\{0\}\) has exact contextual classes \(2\) (1 bit) and contextual
  linear rank \(r=1\), while its ordinary uncontextual observability rank is
  \(2\) (4-state prediction): ordinary rank counts state dimensions that are
  not reachable under the context input alphabet.
- **Nonlinear observation.** With the 4-state affine fixture
  `R_nonlinear_obs` and the nonlinear observation \(g(y)=1\iff y=3\), exact
  contextual classes are \(\{0,1\},\{2\},\{3\}\): 3 classes, 2 bits, while the
  affine machine has ordinary observability rank 2 and \(2^2=4\) states.
  No affine/linear dimension formula can equal \(3\); contextual equivalence
  classes need not be affine cosets or have power-of-two cardinality.
- **Feedback/offloading.** `R_offload` is affine with ordinary observability
  rank 1, but in the toggle environment its exact arbitrary replacement cost is
  \(0\) bits (1 state) because the environment phase carries history. The
  linear context rank of the region alone is not a lower bound on
  \(C(R\mid E)\) for feedback/environment-memory contexts.
- **Nonlinear deterministic dynamics.** Theorems 1–7 use only deterministic
  totality, not linearity, so they remain valid for nonlinear deterministic
  Mealy machines. What fails for nonlinear machines is rank/dimension
  reasoning and \(2^r\) counts, as demonstrated above.

The general linear transfer statement \(r(T\mid U,W)=\operatorname{rank}(W T|_U)\)
and its exact replacement-class characterization are owned by lanes 3 and 9;
the finite-state formula above is the exact state-space specialization when
the reachable set is affine and the context is open-loop linear.

## 4. Canonical fixture (small deterministic tables)

The shared fixture is in `experiments/contextual_theory/fixture.json`; it is
generated/round-tripped by `fixtures.py` and hashed in `results.json`
(`fixture_sha256 = d80b755dbfbe91bd71837b85e3da0519f36e1f1d63732d5fde5857cfaf69a12b`).

**Region \(R_{\mathrm{canonical}}\).** States \(S=\{0,1,2,3\}\) (state bits
\((x_0,x_1)\), state integer \(x_0+2x_1\)), interface inputs \(A=\{0,1\}\),
interface outputs \(B=\{0,1,2,3\}\), initial \(S_0=\{0\}\). It is the affine
map \(x'=Ax+Ba\), \(y=x\) over GF(2) with \(A\) swapping the two bits and
\(B\) adding bit \(0\) when \(a=1\). Tables:

| state \(s\) | input \(a=0\): next / output | input \(a=1\): next / output |
|---|---|---|
| 0 | 0 / 0 | 1 / 0 |
| 1 | 2 / 1 | 3 / 1 |
| 2 | 1 / 2 | 0 / 2 |
| 3 | 3 / 3 | 2 / 3 |

Ordinary minimization of \(R_{\mathrm{canonical}}\) has 4 states (2 bits),
ordinary observability rank 2.

**Environment \(E_{\mathrm{canonical}}\) (parity observation).** One state
\(Q=\{0\}\), external inputs \(I=\{0,1\}\), external outputs \(O=\{0,1\}\),
interface inputs \(A=\{0,1\}\), interface outputs \(B=\{0,1,2,3\}\), initial
\(\{0\}\), \(\omega(0,i)=i\), \(\eta(0,i,b)=0\), and
\(\nu(0,i,b)=\operatorname{parity}(b)\) (outputs \(0,1,1,0\) for
\(b=0,1,2,3\)). This observes one linear functional \(P=[[1,1]]\).

| mode / context | classes / states | bits | notes |
|---|---:|---:|---|
| empty fixed input 0 or 1 | 1 profile | 0 | `find_one_state_replacements` exact; fixed-1 full quotient cost is 2 bits |
| \(E_{\mathrm{canonical}}\) parity | 2 profile classes \(\{0,3\},\{1,2\}\) | 1 | 2-state replacement valid; product min 2; paired lower bound 2; full quotient 4 states/2 bits; parity linear rank 1 |
| full context \(E_{\mathrm{full}}\) | 4 classes | 2 | equals ordinary minimization; quotient 4 states; paired 4 |
| canonical \(T=1\) layered | \(N_t=[1,1]\) | 0 | product layered exact; full context same |
| canonical \(T=2\) layered | \(N_t=[1,2,1]\) | 1 | stationary ordinary min 2 bits but free-clock 1 bit |
| canonical \(T=3\) layered | \(N_t=[1,2,2,1]\) | 1 | full context \(T=3\): \([1,2,4,1]\), 2 bits |

An explicit **non-quotient** 2-state replacement for the canonical parity
context has states \(\{0,1\}\), self-interface inputs \(A=\{0,1\}\), output
symbols \(B\) chosen as \(b=0\) on state 0 and \(b=1\) on state 1, transitions
\(0\xrightarrow{a_0}0\), \(0\xrightarrow{a_1}1\),
\(1\xrightarrow{a_0}1\), \(1\xrightarrow{a_1}0\), initial state 0. Its
observed parity sequence matches \(R_{\mathrm{canonical}}\)'s for every A-word
(and it is valid under \(E_{\mathrm{canonical}}\)), but it is not a Mealy
quotient of \(R_{\mathrm{canonical}}\) (the original states \(0\) and \(3\)
merged into state 0 have different full interface outputs \(0\) and \(3\)); it
is rejected under the full context with shortest counterexample external word
\((1,0,0)\) (`results.json`). This illustrates the quotient/replacement gap
even with linear coarse observation.

## 5. Counterexamples and exact finite verification

All numbers below are exact and reproduced by
`python3 -m experiments.contextual_theory.checker` and
`tests/test_contextual_theory.py`; see `results.json` for machine-readable
tables.

### 5.1 State-profile residual classes can overestimate \(C(R\mid E)\)

Fixture `R_cross_profile`: \(S=\{0,1\}\), \(A=B=\{0,1\}\),
\(\delta(s,a)=s\oplus a\), \(\lambda(s,a)=s\oplus a\), initial \(0\).
Environment `E_cross_profile`: \(Q=\{q_i,q_0,q_1\}\), \(I=\{i_0,i_1\}\),
\(O=\{0,1\}\), initial \(q_i\). At \(q_i\), \(i_0\) emits \(a=0\),
\(i_1\) emits \(a=1\), both hide \(b\) (\(o=0\)) and move to \(q_0\) on \(i_0\)
or \(q_1\) on \(i_1\). At \(q_0\) the environment always emits \(a=0\) and
observes \(b\); at \(q_1\) it always emits \(a=1\) and observes \(b\).

At horizon \(T=2\), layer 1 has reachable pairs \((s_0,q_0)\) and
\((s_1,q_1)\). Their paired residuals are both \(0\), so the paired fixed-q
lower bound is 1 state/0 bits, and a one-state replacement with output map
\(\{0\mapsto0,1\mapsto0\}\) is valid (exhaustively verified; minimum possible
cost 0 bits). However, the state-profile tuple over \(Q_1=\{q_0,q_1\}\) sees
\(s_0\mapsto(0,1)\) and \(s_1\mapsto(1,0)\), giving 2 profile classes/1 bit at
layer 1. The product layered residual realization collapses to
\([1,1,1]\) classes/0 bits. Thus in general
\[
C^{\mathrm{res}}_T(R\mid E) > C_T(R\mid E),
\]
because profile residuals evaluate counterfactual cross pairings and the
environment state can carry the distinguishing phase. At horizon 3 no
one-state replacement works (`exact_zero_bits=false`), confirming that the
collapse is horizon/context specific.

### 5.2 Environment memory offloads R state (toggle/offload)

`R_offload` is the 2-state affine machine \(x'=x+1\), \(y=1+x+a\) over GF(2)
(states \(\{0,1\}\), \(A=B=\{0,1\}\), initial 0). Its ordinary minimization is
2 states/1 bit and its ordinary observability rank is 1 bit. `E_toggle` has
two states whose emitted interface input alternates \(0,1,0,1,\dots\)
independent of \(b\), observes \(b\), and has no branching external input.
Along the closed loop \(s\) toggles together with the environment state, so
\(y=1+x+a=1\) always. Consequently:

- a one-state replacement with \(\lambda'(0)=\lambda'(1)=1\) is valid, so
  \(C_\infty(R_{\mathrm{offload}}\mid E_{\mathrm{toggle}})=0\) bits exactly;
- ordinary minimization and ordinary observability rank both say 1 bit;
- the minimal full Mealy quotient cost in this environment is 1 bit (the
  quotient must keep 2 states);
- the infinite state-profile residual count is 2 classes/1 bit (over all
  reachable environment states), overestimating the true arbitrary minimum;
- the coupled product minimal machine has 1 class/0 bits, and the paired
  lower bound is 0 bits;
- the one-state replacement is invalid in the full context (shortest
  counterexample input \([1]\)), so context dependence is genuine.

This is simultaneously a strict separation from ordinary minimization,
ordinary observability rank, quotient complexity, and the profile invariant.

### 5.3 Feedback inequality strictness and mode separation

As in Theorem 9, \(R_{\mathrm{fp}}\) toggles state and outputs \(b=s\) on the
single interface input \(0\). With \(E_{\mathrm{empty}}\) (observe nothing)
\(C_\infty=0\) bits exactly (one-state replacement). With
\(E_{\mathrm{parity\_fb}}\) (\(q'=q\oplus b\), observation \(q\)) a
one-state replacement is impossible for both output maps, while \(R\) itself
is valid, so \(C_\infty=1\) bit exactly; the paired lower bound and profile
count both give 2 states/1 bit; the product has 4 states/2 bits. We have
\(E_{\mathrm{empty}}\preceq E_{\mathrm{parity\_fb}}\), so monotonicity gives
\(0\le1\), strictly. Every free-clock finite horizon \(T=1,\dots,4\) has
profile/layered bits \(0\), because the closed loop is a single trajectory and
the free clock can encode the phase; the strict feedback inequality is a
stationary/reachable statement, not a free-clock finite-horizon one.

### 5.4 Nonlinear observation and linear-rank failures

- `R_nonlinear_obs` is a 4-state affine machine (all 4 states reachable with
  inputs \(\{0,1\}\), \(y=x\)); `E_nl` observes \(g(y)=1\) iff \(y=3\) (a
  nonlinear AND of the two output bits) with identity external inputs.
  Exact contextual classes are \(\{0,1\},\{2\},\{3\}\): 3 classes, 2 bits,
  while ordinary minimization is 4 states/2 bits and affine observability rank
  is 2 (prediction \(2^2=4\) states). The 3-state replacement produced by the
  singleton-state product quotient is valid and has 3 coupled-reachable
  states; every full Mealy quotient has 4 states/2 bits. Thus class count
  need not be a power of two and no affine dimension formula is exact.
- `R_non_subspace` with allowed input subset \(\{1\}\) reaches exactly 3
  states; exact contextual classes 3 (2 bits) vs linear difference-span
  observability rank 2 (prediction 4 states). The reachable set is not affine
  because the input alphabet is not a subspace.
- `R_restricted` (transition sends every state to state 2; output \(y=x\))
  with allowed input \(\{0\}\) reaches states \(\{0,2\}\): exact contextual
  classes 2 (1 bit), contextual linear rank 1, but uncontextual observability
  rank 2 (4-state prediction). Ordinary rank counts unreachable state
  directions.

### 5.5 Composition

Using \(R_1=R_{\mathrm{canonical}}, E_1=E_{\mathrm{canonical}}\) (\(C=1\) bit)
and \(R_2=R_{\mathrm{fp}}, E_2=E_{\mathrm{full}}\) (\(C=1\) bit), the product
replacement \(R'_1\times R_2\) has 4 coupled-reachable states/2 bits and is
valid in \(E_1\times E_2\). The product profile has 4 classes/2 bits, the
paired lower bound is 2 bits, and the composition inequality
\(2\le1+1\) is tight (`results.json` `composition`).

### 5.6 Environment refinement matrix

For the six canonical environments (empty fixed 0/1, fixed-input observe
0/1, canonical parity, full), the exact simulation-order matrix is recorded in
`results.json`; examples:
\(E_{\mathrm{empty},0}\preceq E_{\mathrm{fixed},0}\preceq E_{\mathrm{full}}\),
\(E_{\mathrm{empty},0}\preceq E_{\mathrm{parity}}\preceq E_{\mathrm{full}}\),
\(E_{\mathrm{empty},1}\preceq E_{\mathrm{fixed},1}\preceq E_{\mathrm{full}}\),
and \(E_{\mathrm{full}}\not\preceq E_{\mathrm{parity}}\) in this order. For
horizons \(T=1,2,3\) and infinite, no refinement edge violates profile-bit
monotonicity; the full-interface quotient is valid in every environment; the
parity replacement is valid in all environments that are coarser than parity
(empty fixed 0/1) as required by validity inclusion.

### 5.7 Law dependence caveat (deterministic random input law)

Take two self-loop states \(s_0,s_1\) with input alphabet \(\{0,1\}\) and
output \(s_0: 1\) on input 0, \(0\) on input 1; \(s_1:0\) on input 0,
\(1\) on input 1. Under the i.i.d. fair input law, the exact distribution over
output words of length 2 is the uniform distribution over \(\{0,1\}^2\) for
**both** states (`Fraction` arithmetic verified in
`results.json::law_dependence_caveat`). Under the all-zero input word, \(s_0\)
outputs \((1,1)\) and \(s_1\) outputs \((0,0)\). Thus if distributional
equivalence is defined only under a fixed input law rather than all external
input words, the induced contextual equivalence relation and cost are
law-dependent. The deterministic theory above avoids this by quantifying over
all external words.

## 6. What fails / explicit scope limits

### 6.1 Arbitrary non-quotient replacements and profile residuals

- A quotient of \(R\) is not WLOG for contextual minimization. Empty-context
  and fixed-input examples have \(C=0\) while \(C^{\mathrm{quot}}>0\); the
  canonical parity context has \(C=1<C^{\mathrm{quot}}=2\); the toggle
  environment has \(C=0<C^{\mathrm{quot}}=1\). Quotients preserve full
  interface behavior (including unobserved outputs/inputs) and cannot merge
  states that differ only outside \(E\).
- Conversely, requiring a replacement to be a quotient can **increase** the
  cost; the optimal replacement may not even be related to \(R\)'s state set
  (e.g. replacing the 4-state canonical region by a 2-state machine with
  outputs chosen in \(B\) to match only observed parity). `C_arb` is defined
  over all deterministic Mealy machines with the same interface, so it is the
  operationally relevant minimum.
- State-indexed residual profiles over all reachable environment states are
  not a formula for \(C(R\mid E)\). They overestimate the arbitrary minimum in
  the cross-profile fixture (\(1\) bit vs \(0\)) and toggle fixture (\(1\) bit
  vs \(0\)) because they inspect counterfactual pairings and ignore memory
  stored for free in the environment state. They are still useful: they are
  monotone under refinement (Theorem 7), upper-bound quotient class counts
  (Theorem 3), and exact under singleton-\(Q\) or interface-complete
  output-faithful feedback-free conditions (Theorems 4–6).
- Product residual minimality (Theorem 1) is exact for the **whole coupled
  product** \(R\otimes E\), but charging only \(R'\) states means \(|Q|\)
  environment states are free. Dividing product class count by \(|Q|\) is only
  a weak lower bound; exact singleton-\(Q\)/feedback-free fixed-q cases are
  stated separately, and general feedback-\(Q>1\) arbitrary synthesis is not
  reduced to a closed formula here.

### 6.2 Cost/clock conventions

- Free-clock layered persistent bits \(\lceil\log_2\max_t n_t\rceil\) differ
  from stationary state bits and from table-bit cost \(\sum_t n_t\). The
  canonical \(T=2\) parity/full examples and the feedback-parity deterministic
  loop show strict differences. Do not mix these units with static tensor
  rank/log-rank, transition-table bits, or runtime.
- Costs count states reachable in the coupled product from declared initial
  sets; states unreachable under \(E\) do not count, while a full quotient may
  have extra unreachable states. If a deployment charges all machine states or
  all transition table bits, numbers change and must be recomputed.
- Horizon \(T=0\) tests no outputs; \(C=0\) trivially. Horizon-specific
  residual partitions are not stationary congruences; a stationary quotient
  can be strictly more expensive than a layered one (canonical ordinary min
  2 bits vs free-clock \(T=2\) 1 bit).

### 6.3 Nonlinear models

- Theorems 1–7 are purely deterministic and therefore hold for arbitrary
  nonlinear deterministic Mealy machines (the residual tree/signature proofs
  do not use linearity). What fails is any formula based on linear rank,
  dimension, \(2^r\) class counts, affine cosets, or linear state-space
  realization. The nonlinear-observation fixture has 3 classes (not a power of
  two) from a 4-state affine machine; nonlinear dynamics can produce arbitrary
  finite partitions and products.
- Linear contextual rank \(r\) is exact only with linear observation, affine
  reachable set (e.g. input subspace allowed) and no feedback/offloading.
  Non-subspace allowed inputs, nonlinear observation, and feedback offloading
  each break a different hypothesis (Theorems 10 and §5.4, §5.2).

### 6.4 Stochastic models

The deterministic proofs use equality of deterministic residual output
functions and the fact that the successor residual class is determined by a
behavior tree. For stochastic transition/output kernels this fails in several
ways (not verified by a full stochastic implementation in this lane; listed as
scope warnings rather than proved quantitative claims):

1. **Residuals are distributions.** Equality of output-trace distributions
   under all input words is law-dependent and, even if exact, does not
   automatically give a well-defined deterministic class transition. Merging
   states by equal residual distributions can be non-lumpable: transition
   distributions over residual classes may depend on the representative state.
   One needs at least probabilistic bisimulation/lumpability (or a weighted
   automaton/Hankel-rank realization theory), which is generally finer than
   trace distributions and can require more states than the number of distinct
   trace-distribution residuals.
2. **Fixed-law equivalence breaks law-independent monotonicity.** The exact
   `Fraction` caveat in §5.7 shows two deterministic states with identical
   output distribution under an i.i.d. fair input law but different under the
   all-zero input word. Environment refinement that changes allowed inputs or
   their probabilities can therefore change the equivalence relation unless
   refinement is law-preserving. Quantifying over all external input words (as
   in this lane) preserves the simulation-order proof, but stochastic
   transition kernels still need probabilistic simulation/bisimulation.
3. **Approximate metrics.** Total-variation/KL/error-bounded equivalence is
   horizon- and tolerance-dependent, errors accumulate under composition, and
   there is no exact residual-class minimality theorem or ceiling-log2 state
   cost without an explicit error-state frontier. None of the exact claims
   here transfer to an approximate/statistical metric.
4. **Stochastic reachability/support.** Zero-probability events, support
   changes under feedback and initial distributions alter which pairs are
   reachable; the deterministic reachability and fixed-q arguments require
   probabilistic support/reachability definitions and corresponding
   assumptions. All exact lane-1 verifications are deterministic.

## 7. Reproduction, artifacts, hashes, open risks

```bash
python3 -m experiments.contextual_theory.checker
python3 -m pytest -q tests/test_contextual_theory.py
python3 -m pytest -q tests
```

Files:

- `experiments/contextual_theory/model.py`: models, coupling, reachability,
  residual signatures, layered and stationary minimization, replacement
  validity/cost, environment refinement search, quotient enumeration,
  composition, singleton-state quotient replacement.
- `experiments/contextual_theory/linear.py`: exact GF(2) affine machines and
  observability-rank baselines.
- `experiments/contextual_theory/fixtures.py`: canonical fixture, explicit
  regions/environments and counterexample fixtures; JSON round-trip.
- `experiments/contextual_theory/fixture.json`: canonical shared fixture
  tables; SHA-256
  `d80b755dbfbe91bd71837b85e3da0519f36e1f1d63732d5fde5857cfaf69a12b`.
- `experiments/contextual_theory/checker.py`: exact deterministic checker;
  writes `results.json`.
- `experiments/contextual_theory/results.json`: exact outputs; deterministic;
  SHA-256 `c7a3347b4cc594eccd20048d2cd16317eeb7b86bedea2f88f7c23a6144eb2b42`.
- `experiments/contextual_theory/notes.md`, `claims.tsv`.
- `tests/test_contextual_theory.py`: 14 exact deterministic tests covering the
  theorems, fixture, counterexamples, monotonicity, composition, linear
  failures, and law-dependence caveat.

**Open risks / questions.**

1. Exact minimal arbitrary replacement synthesis for general feedback
   environments with \(|Q|>1\) is not characterized by a closed formula here.
   We proved exact results for singleton \(Q\), feedback-free paired lower
   bounds, full contexts, and explicit small witnesses, but a general
   decision/search procedure or hardness result remains open.
2. The refinement order \(E_1\preceq E_2\) is sufficient for monotonicity of
   costs and profiles, not complete; a weaker trace/stochastic order that
   preserves monotonicity under feedback without injective input embedding was
   not established.
3. The quotient-optimality theorem (IC + OF + feedback-free) is sufficient and
   clean, but whether state-indexed residual profiles can be exact for a wider
   natural class (e.g. feedback-free with restricted reachable pairings) is
   only partly captured by the fixed-q paired bound.
4. We did not implement a full stochastic or nonlinear rank checker; the
   stochastic cautions in §6.4 are scope/obstruction statements, and the exact
   rational law-dependence example uses deterministic transitions under a
   random input law rather than stochastic state transitions.
5. Composition is proved for parallel/factored products and feedback only via
   refinement monotonicity; serial composition and non-factored feedback
   inequalities are left to lane 5 / future work.
6. No novelty claim is made here; the source/novelty audit is lane 6. The
   deterministic minimality arguments are classical Myhill–Nerode/Mealy
   minimization adapted to the contextual coupling and replacement classes.
