# A2 — General finite extinction obstruction and survival/recurrence classes

*Round 2, Program A (Persistence and extinction). Orientation follows
`DIRECTION.md`, `AUTONOMOUS_ORGANIZATION_AGENDA.md`,
`manuscript_necessary_fabric.md`, `notes/spontaneous_organization/round2/orientation.md`,
and `OPERATOR_DIRECTIVE.md`. No audit loop; additive artifacts only.*

## 0. Orientation record

1. **Question.** Under what conditions does spontaneous damage force permanent
   loss of organization in a finite local-event/Markov world, and when can a
   world instead survive forever or recur to organized states infinitely often?
2. **Alternatives and assumptions.** Apparent persistence may come from a
   supplied potential graph, protected closed class, a repair/conduct cycle
   that avoids the extinction class, an unreachable extinction class, measure
   support (zero-probability events), or an infinite state space that permits
   escape to infinity. The analysis below isolates each of these.
3. **Advance / boundary / failure.** Advance: a general finite-state
   extinction obstruction with explicit hypotheses, exact graph-theoretic
   classification of extinction a.s., positive survival, almost-sure survival,
   recurrent organization and eventual persistence; a quantitative
   spontaneous-damage rank corollary; and the general obstruction for the
   Lane-C symmetric self-maintaining fabric. Boundary: exact small
   counterexamples separating every condition, plus the countable biased-walk
   boundary showing that the finite-state hypothesis is essential. Failure:
   treating "extinction class accessible from the initial state" or "damage
   event exists somewhere" as sufficient for a.s. extinction, or conflating
   hitting a non-closed target with permanent extinction.
4. **No count/checklist substitution.** The exact enumeration below is
   validation and boundary finding; the conceptual content is the conditions
   and their separation, not the number of checked kernels or tests.
5. **Unresolved.** Infinite/growing-state analogues, uniform bounds on
   lifetimes across system families, quasi-stationary scaling and spatial
   geometry dependence are outside this note and remain open (see §8).

## 1. Scope and prior art

The finite-state absorption criterion is classical (Norris; Darroch & Seneta,
and the standard references therein). Hart, Sharir & Pnueli (1983) already show that for finite
state spaces qualitative fair-schedule almost-sure termination depends only on
the transition support topology, via the absence of a \(K\)-ergodic set
(Theorem 2.1, p. 361; Remark (2), p. 362), and prove a fair-schedule zero-one
law (Theorem 2.2, p. 362). What is supplied here is: (i) an explicit
generalization and classification in the event-step/extinction-class language
of this program, with all measure hypotheses separated; (ii) a quantitative
spontaneous-damage rank corollary; (iii) the proof for the current symmetric
self-maintaining model under uniform enabled-event selection; and (iv) an exact
counterexample suite and executable exact check. No priority is claimed for
the underlying finite Markov absorption theorem.

## 2. Formal setting and measure assumptions

### 2.1 Finite Markov kernel

Let \(X\) be a finite nonempty set of states, and let
\(K(x,y)\ge 0\) with \(\sum_y K(x,y)=1\) be a state-homogeneous discrete-time
Markov kernel. The step index \(n\) counts selected events (a declared process
measure, not a supplied physical clock). The **positive-transition graph**
\(G_K\) has a directed edge \(x\to y\) iff \(K(x,y)>0\). A **bottom SCC**
(equivalently closed communicating class) is a nonempty strongly connected
\(C\subseteq X\) with no positive-probability edge leaving \(C\).

Fix an initial law \(\mu\) on \(X\). Let \(\operatorname{supp}(\mu)\) be its
support and \(R_\mu\subseteq X\) the set of states reachable from
\(\operatorname{supp}(\mu)\) by finite paths in \(G_K\) (including length 0).

### 2.2 Finite local-event systems

A finite local-event world consists of a finite site set, finite per-site
alphabets, finite state space \(X=\prod_i A_i\), and a finite event set
\(\mathcal E\). Each event \(e\) has an enabled set \(D_e\subseteq X\) and a
write map \(f_e:D_e\to X\) that writes exactly one site, leaving all other
sites unchanged (the written value may equal the old value). A selection law
\(p(e\mid x)\ge 0\) is declared for \(x\in D_e\), with
\(\sum_{e:\,x\in D_e}p(e\mid x)=1\) whenever the enabled event set
\(E(x)=\{e:x\in D_e\}\) is nonempty. Terminal (deadlock) states with
\(E(x)=\varnothing\) are completed by absorbing stutter \(x\to x\) with
probability \(1\). The induced kernel is

\[
K(x,y)=\sum_{e\in E(x):\,f_e(x)=y}p(e\mid x).
\]

**Uniform enabled-event selection** is \(p(e\mid x)=1/|E(x)|\). **Full
support** means \(p(e\mid x)>0\) for every enabled event. The local-event
structure does not otherwise enter the finite-state theorems below; one-site
writes constrain construction/reachability, not the absorption classification.

*Containment of finite rational Markov chains.* Any finite kernel with
rational entries is a one-site-write finite local-event system with the
whole state as the single site alphabet: for denominator \(D\), create
\(D K(x,y)\) duplicate events guarded by "current state is \(x\)" that write
\(y\); uniform enabled selection then reproduces \(K(x,y)\). This is a
containment statement for the abstract class, not a claim that a fixed local
rule family generates every kernel. Arbitrary real kernels are covered by
declaring general event weights \(p(e\mid x)\).

If event selection depends on history or scheduler memory, the finite-state
theorem applies only after augmenting the state to include that memory (a
Markov lift). The results below do not assume fairness of a scheduler; the
probabilities are those of the declared selection kernel. Fair-schedule
adversarial analogues are distinct (Hart–Sharir–Pnueli).

### 2.3 Extinction class, irreversibility, accessibility, damage

Let \(E\subseteq X\) be nonempty. It is **irreversible (closed/absorbing)**
if \(K(x,E)=1\) for every \(x\in E\). In that case entering \(E\) is
permanent. Define the first-entry index

\[
\tau_E=\inf\{n\ge 0:X_n\in E\},\qquad \tau_E=\infty
\text{ if }E\text{ is never entered}.
\]

Call \(E\) **accessible from \(x\)** if there is a finite positive-probability
path \(x=x_0\to\cdots\to x_n\in E\); accessible from a set \(A\) if accessible
from every \(x\in A\). An **irreversible extinction class** below means a
nonempty closed \(E\) with this irreversibility property; it may contain one or
several bottom SCCs and may have enabled internal events.

**Spontaneous damage** is not used as a vague slogan. The exact accessibility
condition is quantified in Theorem 1. A checkable sufficient certificate,
Theorem 3, uses a distinguished set \(\mathcal D\subseteq\mathcal E\) of
damage/decay events and a rank \(V:X\to\{0,\ldots,M\}\) with
\(V(x)=0\iff x\in E\): every \(x\notin E\) enables some \(d\in\mathcal D\)
with \(p(d\mid x)>0\) and \(V(f_d(x))<V(x)\). This is a single-step rank
descent certificate; the exact condition is merely accessibility of \(E\) from
every reachable state (which in finite state is equivalent to some uniform
finite-word certificate, but not necessarily to monotone single-step rank
descent).

### 2.4 Measure assumptions and quantities

Every statement below is for a fixed finite \(X\), a declared initial law
\(\mu\), the discrete event-step Markov kernel \(K\), and a closed extinction
set \(E\), unless a theorem explicitly drops an assumption. We distinguish:

* \(q_E(\mu)=\Pr_\mu(\tau_E<\infty)\) (extinction probability; equals
  permanent absorption only because \(E\) is closed);
* \(s_E(\mu)=1-q_E(\mu)=\Pr_\mu(\tau_E=\infty)\) (**positive survival** if
  \(s_E>0\), **almost-sure survival** if \(s_E=1\));
* for a declared organization set \(O\subseteq X\),
  \(r_O(\mu)=\Pr_\mu(X_n\in O\ \text{infinitely often})\) (**positive
  recurrent organization** if \(r_O>0\), **almost-sure recurrent
  organization** if \(r_O=1\));
* \(p^{\mathrm{pers}}_O(\mu)=\Pr_\mu(\exists n_0\,\forall n\ge
  n_0,\ X_n\in O)\) (**eventual persistence in \(O\)**).

The expectation \(\mathbb E_\mu[\tau_E]\) is extended-real valued; it is
infinite if \(s_E(\mu)>0\).

## 3. Theorem 1 — finite extinction obstruction

**Theorem 1 (finite absorption/extinction dichotomy).** Let \(X\) be finite,
\(K\) a Markov kernel, \(E\subseteq X\) nonempty and closed, and \(\mu\) an
initial law. The following are equivalent:

1. \(q_E(\mu)=\Pr_\mu(\tau_E<\infty)=1\) (extinction almost surely).
2. \(E\) is accessible from every state in \(R_\mu\).
3. Every bottom SCC of \(G_K\) reachable from \(\operatorname{supp}(\mu)\) is
   contained in \(E\) (equivalently meets \(E\), since \(E\) is closed).

If these hold, let \(T=R_\mu\setminus E\) and let \(Q=(K(x,y))_{x,y\in T}\)
be the restricted substochastic matrix. Then:

* \(\rho(Q)<1\), \((I-Q)\) is invertible, the fundamental matrix
  \(N=(I-Q)^{-1}=\sum_{n\ge0}Q^n\) exists, and
  \[
  \mathbb E_\mu[\tau_E]=\mu_T^{\mathsf T}N\mathbf 1<\infty,
  \qquad
  \Pr_\mu(\tau_E>n)=\mu_T^{\mathsf T}Q^n\mathbf 1 .
  \]
* There exist \(C<\infty\) and \(\theta\in(0,1)\) with
  \(\Pr_\mu(\tau_E>n)\le C\theta^n\) for all \(n\). If \(Q\) is irreducible
  with spectral radius \(\rho(Q)\), the left Perron–Frobenius eigenvector of
  \(Q\), normalized to a probability vector, is the quasi-stationary
  distribution; if \(Q\) is also non-cyclic (primitive), the conditional law
  given \(\tau_E>n\) converges to it (Yaglom limit), independent of the
  transient initial law. If \(Q\) is reducible, the limit can depend on
  initial class/dominant classes (Darroch–Seneta §9, pp. 98–99).
* The qualitative classification — whether \(q_E(\mu)=1\), \(q_E(\mu)=0\),
  or \(0<q_E(\mu)<1\) — and the criterion (2)/(3) depend only on the support
  graph \(G_K\), not on positive probability magnitudes. In the mixed case the
  exact value of \(q_E(\mu)\), expected times, tails and quasi-stationary laws
  do depend on the magnitudes.

If any condition fails, then at least one reachable bottom SCC \(C\) is
disjoint from \(E\); consequently \(s_E(\mu)>0\), no positive-probability
transition exits \(C\), and \(\mathbb E_\mu[\tau_E]=\infty\).

**Proof.** Let \(C\) be a bottom SCC reachable from \(R_\mu\). If
\(C\cap E=\varnothing\), all edges in \(C\) stay in \(C\) and all are
positive-probability edges; any finite path from \(\operatorname{supp}(\mu)\)
to \(C\) has positive probability, after which the chain stays in \(C\)
forever with probability \(1\). Hence \(s_E(\mu)\ge
\Pr_\mu(\text{hit }C)>0\), giving (1)\(\Rightarrow\)(3). Conversely, if
\(s_E(\mu)>0\), then on the positive-probability event \(\{\tau_E=\infty\}\)
the finite chain remains in the finite set \(R_\mu\setminus E\) forever; it
must eventually enter some bottom SCC \(C\subseteq R_\mu\setminus E\)
disjoint from \(E\). Thus (1) fails when (3) fails. Equivalence of (2) and
(3): every state in finite \(R_\mu\) reaches a bottom SCC; if every bottom SCC
meets \(E\), follows a path to that SCC then to its \(E\)-state. Conversely,
if a bottom SCC \(C\subseteq R_\mu\setminus E\) exists, no state of \(C\) can
reach \(E\), because leaving \(C\) would require a positive edge out of a
closed SCC. The matrix statements are the standard finite absorbing-chain
theorem: \(Q^n\to0\) entrywise iff no closed class lies inside \(T\); since
\(T\) is finite, this is equivalent to \(\rho(Q)<1\); then
\(\sum Q^n=(I-Q)^{-1}\) converges with finite entries and the tail identity
is immediate. \(\square\)

**Local-event specialization.** If a finite local-event system has Markov
selection kernel \(p(e\mid x)\), the theorem applies to the induced \(K\).
Under uniform enabled-event selection, \(G_K\) has an edge for every enabled
event transition; terminal states are absorbing stutter. Under arbitrary
weights, only events with \(p(e\mid x)>0\) appear in \(G_K\).

## 4. Theorem 2 — classification by bottom classes and exact formulas

Let \(\mathcal B_\mu\) be the set of bottom SCCs of \(G_K\) reachable from
\(\operatorname{supp}(\mu)\). For each \(C\in\mathcal B_\mu\), let
\[
h_C(x)=\Pr_x(\text{the chain eventually enters }C).
\]
Then \(\sum_{C\in\mathcal B_\mu}h_C(x)=1\) for every \(x\in R_\mu\), and
each \(h_C\) is the unique solution of the finite linear system
\(h_C(x)=\sum_{y}K(x,y)h_C(y)\) on transient states with boundary
\(h_C=1\) on \(C\) and \(h_C=0\) on other bottom classes. All quantities
below are exact rationals when \(K\) is rational. With \(E\) closed and
\(O\subseteq X\) arbitrary (in applications \(O\cap E=\varnothing\)):

\[
\begin{aligned}
q_E(\mu)&=\Pr_\mu(\tau_E<\infty)
 =\sum_{C\in\mathcal B_\mu,\ C\subseteq E}h_C(\mu),\\
s_E(\mu)&=\Pr_\mu(\tau_E=\infty)
 =\sum_{C\in\mathcal B_\mu,\ C\cap E=\varnothing}h_C(\mu),\\
r_O(\mu)&=\Pr_\mu(X_n\in O\ \text{i.o.})
 =\sum_{C\in\mathcal B_\mu,\ C\cap O\ne\varnothing}h_C(\mu),\\
p^{\mathrm{pers}}_O(\mu)
 &=\Pr_\mu(\exists n_0\,\forall n\ge n_0,\ X_n\in O)
 =\sum_{C\in\mathcal B_\mu,\ C\subseteq O}h_C(\mu).
\end{aligned}
\]

The last two identities use that in a finite irreducible closed class every
state is visited infinitely often almost surely (if \(C\cap O\ne\varnothing\)),
and if \(C\not\subseteq O\) then states of \(C\setminus O\) are visited
infinitely often almost surely.

| Regime | Exact graph criterion |
|---|---|
| Extinction a.s. (\(q_E=1\)) | \(\forall C\in\mathcal B_\mu,\ C\subseteq E\) (iff \(E\) accessible from \(R_\mu\)) |
| Positive survival (\(s_E>0\)) | \(\exists C\in\mathcal B_\mu,\ C\cap E=\varnothing\) |
| Almost-sure survival (\(s_E=1\)) | \(\forall C\in\mathcal B_\mu,\ C\cap E=\varnothing\) (iff \(E\) unreachable from \(\operatorname{supp}(\mu)\) when \(E\) closed) |
| Positive recurrent organization in \(O\) (\(r_O>0\)) | \(\exists C\in\mathcal B_\mu,\ C\cap O\ne\varnothing\) |
| Almost-sure recurrent organization in \(O\) (\(r_O=1\)) | \(\forall C\in\mathcal B_\mu,\ C\cap O\ne\varnothing\) |
| Almost-sure eventual persistence in \(O\) (\(p^{\mathrm{pers}}_O=1\)) | \(\forall C\in\mathcal B_\mu,\ C\subseteq O\) |

Consequences and qualifications:

* If \(E\) is closed and \(O\cap E=\varnothing\), then \(r_O>0\Rightarrow
  s_E>0\) and \(r_O=1\Rightarrow q_E=0\). The converses fail: surviving forever
  does not imply recurrent organization (Example 2), and recurrent
  organization does not imply eventual persistence at every step (Example 4).
* There is no unconditional zero-one law for \(q_E(\mu)\). If both an
  \(E\)-bottom class and a non-\(E\) bottom class are reachable, then
  \(0<q_E<1\) (Example 1). The Hart–Sharir–Pnueli zero-one statement is for
  the fair-schedule infimum \(h^*_{iX}\), not for this fixed-kernel
  probability; do not conflate them.
* Because \(X\) is finite, positive survival is automatically eventual
  confinement to some bottom class \(C\subseteq X\setminus E\), with every
  state of \(C\) visited infinitely often a.s. Thus "recurrent" in the bare
  Markov-chain sense is automatic on survival; the nontrivial regimes are
  recurrence in a declared organized set \(O\) and eventual persistence in
  \(O\).
* If \(E\) is a target that is not closed, hitting \(E\) with probability one
  does not imply permanent extinction; the chain can leave \(E\) and recur
  elsewhere (Example 3). Irreversibility is a hypothesis, not a conclusion.

## 5. Theorem 3 — spontaneous-damage rank certificate and quantitative bound

**Theorem 3.** Let \(X\) be finite, \(K\) a kernel, \(E\subseteq X\) nonempty
and closed. Suppose there exist an integer \(M\ge1\), a function
\(V:X\to\{0,1,\ldots,M\}\) with \(V(x)=0\iff x\in E\), and
\(0<\varepsilon\le1\) such that for every \(x\notin E\),
\[
\Pr(V(X_1)<V(x)\mid X_0=x)\ \ge\ \varepsilon .
\]
Then:

1. From every \(x\in X\setminus E\), with probability at least
   \(\varepsilon^M\) the chain reaches \(E\) within at most \(M\) steps.
   Consequently extinction occurs almost surely from every initial law, and
   every reachable bottom SCC is contained in \(E\).
2. For every \(k\ge1\),
   \[
   \Pr_\mu(\tau_E>kM)\le(1-\varepsilon^M)^k .
   \]
3. \(\mathbb E_\mu[\tau_E]\le M/\varepsilon^M<\infty\), and the transient
   block \(Q\) on \(X\setminus E\) satisfies
   \(\rho(Q)\le(1-\varepsilon^M)^{1/M}<1\).
4. Conversely, in finite state, accessibility of \(E\) from every
   \(x\in X\setminus E\) is equivalent to the existence of such a uniform
   rank certificate: take \(V(x)\) to be the shortest-path distance from \(x\)
   to \(E\) in \(G_K\), \(M=\max_{x\notin E}V(x)\), and choose for each
   \(x\notin E\) a support edge \(x\to y\) with \(V(y)=V(x)-1\);
   \(\varepsilon=\min_{x\notin E}K(x,y_x)>0\) is positive because \(X\) is
   finite.

**Proof.** For (1), condition on any state at a block start. As long as
\(V>0\), the event "the next step strictly decreases \(V\)" has conditional
probability at least \(\varepsilon\); the intersection of at most \(V(x)\le
M\) such events has probability at least \(\varepsilon^{V(x)}\ge
\varepsilon^M\). Every strict decrease lowers the integer \(V\) by at least
one, so after at most \(M\) decreases \(V=0\), i.e. \(X\in E\). The Markov
property makes block failure probability at most \(1-\varepsilon^M\), giving
(2). Summing the tail gives
\(\mathbb E_\mu[\tau_E]\le M\sum_{k\ge0}(1-\varepsilon^M)^k=M/\varepsilon^M\).
The block inequality \(Q^M\mathbf1\le(1-\varepsilon^M)\mathbf1\) and the
spectral-radius formula \(\rho(Q)=\lim_{r\to\infty}\|Q^r\|^{1/r}\) give the
bound in (3). Part (4) is the shortest-path construction. \(\square\)

For a finite local-event world with **uniform enabled-event selection** and
an enabled rank-decreasing damage event at every \(x\notin E\), we may take
\(\varepsilon=1/|\mathcal E|\) and
\[
\Pr_\mu(\tau_E>kM)\le\left(1-|\mathcal E|^{-M}\right)^k,
\qquad
\mathbb E_\mu[\tau_E]\le M|\mathcal E|^M .
\]
The bounds are deliberately crude; they establish the qualitative
obstruction and finiteness of the mean without assuming symmetry, graph
topology, or one-site specifics beyond finite state and accessibility.

## 6. Application: the current symmetric self-maintaining fabric

Consider the Lane-C symmetric fabric with \(n\) nodes, a finite potential
pair set \(P\) of size \(m=|P|\), node activity in \(\{0,1\}\), edge
lifetimes in \(\{0,1,\ldots,L\}\), and one-site-write events `grow` (XOR
boundary), `conduct` in both directions, `renew`, `decay_node_i`,
`decay_edge_pair`. The state space has
\[
|X|=2^n (L+1)^m
\]
states, and the event set has \(|\mathcal E|=n+5m\) events (for each pair:
grow, two conducts, renew, edge decay; plus one node decay per node). Let
\(E=\{(0,\ldots,0)\}\) be the all-inactive state. It is closed and terminal:
no grow/conduct/renew event is enabled when every node and edge register is
zero, and no decay is enabled.

Define the integer rank
\[
V(s)=\sum_{i=1}^n s_i+\sum_{p\in P}e_p(s),\qquad
M=n+mL .
\]
Then \(V(s)=0\iff s\in E\), and \(V\in\{0,\ldots,M\}\). From every
\(s\notin E\), at least one positive node or positive edge site exists, so
its decay event is enabled; every decay event lowers \(V\) by exactly \(1\).
Thus the rank-descent hypothesis of Theorem 3 holds. Under uniform
enabled-event selection, \(\varepsilon\ge1/(n+5m)\), and therefore:

* the all-inactive state is reached almost surely from every initial state
  (in particular from every single-seed state);
* \(\Pr_s(\tau_E>kM)\le(1-(n+5m)^{-M})^k\), so the extinction tail is
  geometric with an explicit (very small) uniform rate;
* \(\mathbb E_s[\tau_E]\le M(n+5m)^M<\infty\);
* there is no positive survival, no reachable closed class disjoint from
  \(E\), and no recurrent organization in any \(O\subseteq X\setminus E\).

This proves the finite extinction obstruction for the current symmetric model
for all finite \(n,m,L\) at once, and in fact for any finite potential pair
set and any parameter settings in which the decay events remain and no
constructive event is enabled at all-inactive. Symmetry, equivariance,
one-site locality and graph topology are not used in the extinction argument;
they matter for formation/cost questions, not for this obstruction.

**Exact miniature calibration.** The script builds the \(n=2\), \(K_2\),
\(L=2\) instance (12 states, 7 events) and solves the exact rational linear
system under uniform enabled-event selection. From the single seed
\((1,0,0)\), all 12 states are reachable, the unique bottom SCC is
\(\{(0,0,0)\}\), \(q_E=1\), and
\[
\mathbb E_{(1,0,0)}[\tau_E]=\frac{136}{43}\approx3.1627907 ,
\]
within the crude bound \(M|\mathcal E|^M=4\cdot7^4=9604\). This finite
calibration is not a large-\(n\) scaling claim.

**No uniform lifetime bound across sizes.** Finite-state a.s. extinction does
not make lifetimes uniformly bounded in \(n\). For the contact process on a
finite graph, the empty configuration is reached a.s. (Mountford et al.,
p. 2), yet for \(\lambda>\lambda_c(\mathbb Z)\) the expected extinction time
on bounded-degree trees grows exponentially in the number of vertices
(Theorems 1.1–1.2, pp. 3–4). The finite-state obstruction and lifetime
scaling are separate questions.

## 7. Exact small counterexamples and boundaries

All finite examples below are also checked symbolically in
`experiments/spontaneous_organization/round2/a_persistence_and_extinction/general_extinction.py`.
Rows list nonzero transitions; all omitted entries are zero.

### Example 1 — accessible from the start is not enough; mixed extinction/survival

\(X=\{0,1,2\}\), initial \(0\), \(E=\{1\}\), \(O=\{2\}\):
\[
0\to1\ (1/2),\quad 0\to2\ (1/2),\quad 1\to1,\quad 2\to2.
\]
\(E\) is closed and accessible from the initial state. Bottom SCCs reachable
from \(0\): \(\{1\}\subseteq E\) and \(\{2\}\cap E=\varnothing\). Exact:
\[
q_E=\tfrac12,\quad s_E=\tfrac12,\quad r_O=\tfrac12,\quad
p^{\mathrm{pers}}_O=\tfrac12 .
\]
Thus \(E\) accessible from the initial state alone does not yield a.s.
extinction, and \(q_E\) can lie strictly between 0 and 1. The missing
hypothesis is accessibility from the *other reachable bottom class* (from
state 2, \(E\) is unreachable).

### Example 2 — positive survival without recurrent organization; deadlock outside \(E\)

\(X=\{0,1,2\}\), initial \(0\), \(E=\{2\}\), \(O=\{0\}\):
\[
0\to1,\quad 1\to1,\quad 2\to2.
\]
Global bottom SCCs are \(\{1\}\) and \(\{2\}\); only \(\{1\}\) is reachable
from 0. \(E\) is closed but unreachable. Exact: \(q_E=0\), \(s_E=1\),
\(r_O=0\), \(p^{\mathrm{pers}}_O=0\). State 1 is a terminal deadlock
outside \(E\) (absorbing stutter). This example shows (i) the reachability
qualifier in "every reachable bottom SCC meets \(E\)" is essential; (ii)
positive/almost-sure survival does not imply recurrent organization in \(O\);
(iii) terminal deadlocks must be placed in \(E\) or counted as survival.

### Example 3 — hitting \(E\) a.s. without irreversibility is not extinction

\(X=\{0,1\}\), initial \(0\), candidate target \(E=\{1\}\), \(O=\{0\}\):
\[
0\to0\ (1/2),\quad 0\to1\ (1/2),\quad
1\to0\ (1/2),\quad 1\to1\ (1/2).
\]
This chain is irreducible on \(\{0,1\}\), so \(\Pr_x(\tau_E<\infty)=1\) for
both \(x\) (exact first-hitting solution \(h_0=h_1=1\)). But \(E\) is not
closed: the unique bottom SCC is \(\{0,1\}\), and
\[
\Pr(\text{eventually stay in }E)=0,\qquad
r_O=1\quad (O=\{0\}).
\]
Hitting a non-closed target almost surely is not permanent extinction;
irreversibility (or replacing \(E\) by an absorbing class) is required.

### Example 4 — recurrent organization a.s. but not eventual persistence

\(X=\{0,1,2\}\), initial \(0\), \(E=\{2\}\), \(O=\{0\}\):
\[
0\to1,\quad 1\to0,\quad 2\to2.
\]
\(E\) is unreachable; the unique reachable bottom SCC is \(\{0,1\}\), which
intersects \(O\) but is not contained in \(O\). Exact: \(q_E=0\), \(s_E=1\),
\(r_O=1\), \(p^{\mathrm{pers}}_O=0\). \(O\) is visited at every even time a.s.,
but state 1 is visited infinitely often a.s.; recurrent organization is
strictly weaker than continuous eventual occupancy.

### Example 5 — a.s. extinction with exact rational mean, tail and QSD

\(X=\{0,1,2\}\), initial \(0\), \(E=\{2\}\):
\[
\begin{aligned}
0&\to0\ (1/4),\quad 0\to1\ (1/2),\quad 0\to2\ (1/4),\\
1&\to0\ (1/2),\quad 1\to1\ (1/4),\quad 1\to2\ (1/4),\\
2&\to2 .
\end{aligned}
\]
Every state reaches \(E\); the unique bottom SCC is \(\{2\}\). Transient
block \(Q=\begin{pmatrix}1/4&1/2\\1/2&1/4\end{pmatrix}\) has both row sums
\(3/4\), is primitive (\(Q^2>0\)), and has \(\rho(Q)=3/4\). Exact:
\[
q_E=1,\quad \mathbb E_0[\tau_E]=\mathbb E_1[\tau_E]=4,\quad
\Pr_x(\tau_E>n)=\left(\tfrac34\right)^n\ \ (x=0,1),
\]
with unique quasi-stationary distribution \((1/2,1/2)\) and survival factor
\(3/4\). This realizes Theorem 1 and the quasi-stationary statement with
exact rational values.

### Example 6 — countable-state boundary: accessibility everywhere is not a.s. extinction

Let \(X=\{0,1,2,\ldots\}\), \(E=\{0\}\), \(0\to0\), and for \(i\ge1\),
\[
i\to i+1\ (p=2/3),\qquad i\to i-1\ (q=1/3).
\]
\(E\) is closed and accessible from every state (take \(i\) down-steps, with
probability \(3^{-i}>0\)). Nevertheless the first-hitting probabilities are
the minimal nonnegative solution of \(h_0=1\),
\(h_i=\tfrac23 h_{i+1}+\tfrac13 h_{i-1}\), namely
\[
\Pr_i(\tau_0<\infty)=\left(\frac qp\right)^i=\left(\frac12\right)^i<1
\qquad (i\ge1).
\]
From state 1, extinction probability is \(1/2\) and survival probability
\(1/2\); the chain may escape to infinity. This is the exact boundary showing
that finiteness of \(X\) (hence a uniform positive-probability path bound) is
essential. The infinite contact process on \(\mathbb Z^d\) with
\(\lambda>\lambda_c\) is a further standard positive-survival boundary
(Mountford et al., p. 2).

### Exhaustive exact check

The script enumerates all 216 three-state kernels with rows chosen from the
six half-integral distributions, all closed nonempty \(E\), all
\(O\subseteq X\setminus E\), and all initial states:
486 closed-\(E\) cases, 972 \((E,O)\) cases, 2916 initial-state checks,
29,808 exact assertions, 0 failures. It separately verifies that all 216
kernels are realized exactly by one-site-write local-event systems with
uniform enabled-event selection via duplicated guarded events. Example 3 is
checked by exact first-hitting linear solve; all named exact values are
computed with `Fraction`, not floating point.

## 8. What remains open / limits of this note

* The classification is finite-state. Countable/infinite-state worlds need
  accessibility plus a uniform recurrence/no-escape condition; the biased walk
  and supercritical contact process show the finite criterion fails, and
  infinite-state zero-one laws are not automatic (see
  `notes/spontaneous_organization/hierarchy/SYNTHESIS_AND_COUNTEREXAMPLES.md`
  §5.2 on W2/W9 for related fairness/measure boundaries).
* The result is about survival/extinction of the Markov chain, not about
  cumulative generative organization; a surviving closed class may be static
  or non-generative. Recurrent organization in a declared \(O\) must be
  measured separately, and \(r_O>0\) does not imply eventual persistence or
  generativity.
* Uniform expected-time bounds across growing families are not provided; the
  rank bound \(M|\mathcal E|^M\) grows with the system. Quasi-stationary
  scaling (logarithmic/polynomial/exponential) and dependence on geometry are
  separate Program A/B/C questions.
* Quasi-stationary convergence is stated only under irreducibility and
  non-cyclicity of the transient block; reducible \(Q\) limits may depend on
  initial class and dominant eigenvalue multiplicities (Darroch–Seneta §9).
  Periodicity can cause oscillation of conditional distributions.
* The local-event containment via duplicated one-site events is an abstract
  embedding; it does not show that a fixed homogeneous local rule family
  generates arbitrary kernels, nor does it address symmetry breaking or
  formation probabilities.
* No physical, quantum, gravitational, or agency lift is claimed.

## 9. Primary-source ledger and exact locators

Read from the source PDFs unless marked otherwise.

1. **S. Hart, M. Sharir, A. Pnueli (1983).** “Termination of Probabilistic
   Concurrent Programs.” *ACM Transactions on Programming Languages and
   Systems* 5(3):356–380. DOI
   [10.1145/2166.357214](https://doi.org/10.1145/2166.357214). PDF:
   <https://math.huji.ac.il/~hart/papers/term-pr.pdf>. Read: model and
   schedule definitions pp. 358–360; K-ergodic definition and Theorem 2.1
   p. 361; Theorem 2.2 (fair-schedule zero-one law for \(h^*\)) p. 362;
   Remark (2) on independence from positive probability values p. 362.
   *Use:* prior art for finite-state support-only qualitative termination;
   distinct from the fixed-kernel Markov classification here.
2. **J. N. Darroch, E. Seneta (1965).** “On Quasi-Stationary Distributions
   in Absorbing Discrete-Time Finite Markov Chains.” *Journal of Applied
   Probability* 2(1):88–100. DOI
   [10.2307/3211876](https://doi.org/10.2307/3211876). PDF:
   <https://zhanghanjun.weebly.com/uploads/9/5/0/0/9500832/on_quasi-stationary_distributions_in_absorbing_discrete-time_finite_markov_chains.pdf>.
   Read: transient set and indecomposable \(Q\) assumptions pp. 88–89;
   stationary conditional distribution equations (9)–(10) and \(\rho\)
   eigenvalue pp. 91–92; non-cyclic Yaglom limit p. 92; decomposable-\(Q\)
   dependence on initial law/dominant classes §9 pp. 98–99; mean-visit matrix
   \(M=[I-Q]^{-1}\) p. 90.
3. **J. R. Norris (1997).** *Markov Chains*. Cambridge University Press.
   PDF read:
   <https://cape.fcfm.buap.mx/jdzf/cursos/procesos/libros/norris.pdf>. Read:
   §1.2 class structure and definitions pp. 10–11; Exercise 1.2.2 (finite
   chain has at least one closed communicating class) p. 12; Theorem 1.3.2
   (hitting probabilities as minimal nonnegative solution) p. 13;
   Example 1.3.3 (gambler's ruin, \(h_i=(q/p)^i\) for \(p>q\)) p. 15;
   Theorem 1.3.5 (mean hitting times minimal nonnegative solution) p. 17;
   Theorem 1.5.3 (recurrence/transience dichotomy, recurrence gives
   infinitely many visits) p. 26, Theorem 1.5.6 (every finite closed class
   is recurrent) p. 27, and Theorem 1.5.7 (irreducible recurrent chains hit
   every state with probability 1) p. 28.
   *Use:* standard finite hitting/mean-time theory and the exact biased-walk
   boundary.
4. **T. Mountford, J.-C. Mourrat, D. Valesin, Q. Yao (2016).** “Exponential
   extinction time of the contact process on finite graphs.” *Stochastic
   Processes and their Applications* 126(7):1974–2013. DOI
   [10.1016/j.spa.2016.01.001](https://doi.org/10.1016/j.spa.2016.01.001);
   arXiv:1203.2972. PDF:
   <https://perso.ens-lyon.fr/jean-christophe.mourrat/contactexp.pdf>. Read:
   p. 1 definition of the contact process and finite/infinite phases; p. 2
   “If \(G\) is a finite graph, then the contact process on \(G\) dies out”
   and infinite \(\mathbb Z^d\) positive survival for \(\lambda>\lambda_c\);
   Theorems 1.1 and 1.2 pp. 3–4 (exponential expected extinction time and
   metastability on bounded-degree trees).
   *Use:* finite a.s. extinction can coexist with exponential lifetime
   scaling; infinite-state positive-survival boundary.

No external literature result is used as proof of a new claim beyond what is
stated in the cited theorem/locator above.

## 10. Executable verification and outputs

Script:
`experiments/spontaneous_organization/round2/a_persistence_and_extinction/general_extinction.py`
(stdlib only; exact `Fraction` arithmetic). Run:

```
python3 experiments/spontaneous_organization/round2/a_persistence_and_extinction/general_extinction.py
```

Recorded output (abridged to the load-bearing values; full JSON is printed by
the script):

* `all_assertions_passed: true`
* Examples: Example 1 \(q_E=s_E=r_O=p^{\mathrm{pers}}_O=1/2\); Example 2
  \(q_E=0,s_E=1,r_O=p^{\mathrm{pers}}_O=0\); Example 3 \(P(\text{hit }E)=1\),
  \(P(\text{eventually stay in }E)=0\), \(r_O=1\); Example 4
  \(q_E=0,s_E=1,r_O=1,p^{\mathrm{pers}}_O=0\); Example 5
  \(q_E=1,\mathbb E_0\tau=\mathbb E_1\tau=4,\Pr_0(\tau>n)=(3/4)^n\);
  biased walk \(P_i(\text{hit }0)=2^{-i}\) for \(i=1,\ldots,5\), escape from
  state 1 \(=1/2\).
* Exhaustive three-state half-integral kernels: 216 kernels, 486 closed-\(E\)
  cases, 972 \((E,O)\) cases, 2916 initial-state checks, 29,808 asserts,
  0 failures; 216/216 local-event encodings exact.
* Miniature symmetric fabric \(n=2,K_2,L=2\): 12 states, 7 events, all 12
  reachable from \((1,0,0)\), unique bottom SCC \(\{000\}\), \(q_E=1\),
  exact \(\mathbb E\tau=136/43\), rank-descent condition true, crude bound
  \(4\cdot7^4=9604\).

Lane-A control hooks covered by this A2 subprogram (while lane packaging is
left to the lane manifest): `absorbing_extinction_class_witness` (Theorem 1/3
and Example 5); `quasi_stationary_conditioning_declared` (Theorem 1 states
irreducible/non-cyclic Q and conditioning on \(\tau_E>n\); Example 5 has a
primitive transient block); `finite_size_control` (miniature exact \(n=2\),
countable biased-walk boundary, and contact-process finite/infinite
comparison).
