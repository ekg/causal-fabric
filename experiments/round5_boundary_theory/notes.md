# Lane 3 — Boundary-process theory (Round 5)

**Status labels:** `proved` (theorem proof in this file, often with exact finite
checking on small fixtures), `independently reproduced` (not claimed here),
`numerically supported` (not used; all computations exact), `conjectural`,
`refuted`.  Machine-readable claims are in `claims.tsv`; exact outputs are in
`results.json`; the checker is `checker.py`.

## 0. Scope and relation to Round 4

Round 4 (`report_round4.md`) used a deterministic Mealy region \(R\) coupled to
an environment \(E\), and found that the \(h\ge 2\) operational benchmark's
"environment" was a per-time reachable boundary **alphabet** schedule
\(A_0,\ldots,A_{T-1}\), ignoring correlations between boundary symbols at
different times.  This lane replaces that abstraction by an explicit boundary
process and gives exact deterministic theory for the replacement.

All statements here are **exact deterministic** finite-state statements:
finite total Mealy regions, finite partial deterministic trace generators
(regular prefix-closed boundary-input languages), finite deterministic
Round-4-style environments, exact integer state counts, and exact rational
input-law distributions in the scope-separation section.  There is no floating
point, SVD, numeric rank, or approximate metric.

### Cost conventions (explicit)

- **Layer convention:** a horizon-\(T\) layered replacement has finite layers
  \(U_0,\ldots,U_T\) with total maps \(\delta_t:U_t\times A\to U_{t+1}\),
  \(\lambda_t:U_t\times A\to B\) for \(t<T\) and a free clock (layer index).
- **Persistent bits** are \(\lceil\log_2(\max_{0\le t\le T} n_t)\rceil\), where
  \(n_t\) is the number of distinct replacement states reachable at layer
  \(t\) under words in the allowed language from the declared initial map; one
  state gives \(0\) bits.  Stationary/infinite cost uses
  \(\lceil\log_2 n\rceil\) for the number \(n\) of replacement states
  reachable under allowed words.
- **Table states** are \(\sum_t n_t\), including a one-state terminal sink at
  layer \(T\) when length-\(T\) words exist.
- **Environment states are free** (Round-4 convention); only replacement
  states are charged.  Interface, encoder, initialisation, and transition
  table bits are reported only where explicitly named; program/amortized
  sharing is lane 1/2 scope; runtime is not modelled here.  No claim in this
  lane charges program size or treats state bits as tensor rank.

## 1. Boundary processes and per-time alphabet projection

### 1.1 Trace generator

A **boundary trace process** is a finite partial deterministic automaton

\[
G=(Q,A,\mu,Q_0),\qquad \mu:Q\times A\rightharpoonup Q,
\]

with finite nonempty \(Q\), boundary input alphabet \(A\), nonempty
\(Q_0\subseteq Q\), and partial transition \(\mu\).  Its **trace language**

\[
L(G)=\{a_0\cdots a_{k-1}\in A^* :
\exists q_0\in Q_0,\ \mu(q_0,a_0),\ldots,\mu(q_{k-1},a_{k-1})
\text{ all defined}\}
\]

is prefix-closed and contains \(\varepsilon\).  Write
\(\mathrm{En}(q)=\{a\in A:\mu(q,a)\downarrow\}\).  For a horizon \(T\ge0\),
let \(L_T(G)=L(G)\cap A^{\le T}\).

The finite regular trace set is the primitive boundary-process semantics.
A deterministic generator with several enabled symbols from one state allows
the adversary/environment to choose any path; an external scheduler is not
needed.  A finite group of initial states can select different phases or
components.

### 1.2 Per-time alphabet projection (alphabet abstraction)

For a prefix-closed language \(L\subseteq A^*\) and step \(t\ge0\), define

\[
A_t(L)=\{a\in A:\exists u\in L,\ |u|=t,\ ua\in L\}.
\]

The **projection-to-per-time-alphabet abstraction** over horizon \(T\) is the
Cartesian product language

\[
P_T(L)=\{a_0\cdots a_{T-1}\in A^T:
a_t\in A_t(L)\ \text{for all }0\le t<T\},
\]

with prefix closure.  Equivalently \(P_T(L)=L(G^{T}_{\mathrm{alph}})\), where
the layered alphabet-abstraction generator has states \(0,\ldots,T\), initial
\(0\), and transitions \((t,a)\to t+1\) for every \(a\in A_t(L)\).
`core.alphabet_abstraction_automaton` constructs this generator;
`core.per_time_alphabets` and `core.projection_words` compute the schedule and
language exactly.

**Immediate inclusion.**  For every prefix-closed \(L\) and every \(T\),
\[
L\cap A^{\le T}\ \subseteq\ P_T(L).
\]
Indeed, if \(u=a_0\cdots a_{k-1}\in L\) and \(t<k\), then \(a_t\in A_t(L)\) by
definition, so \(u\in P_T(L)\).

This is exactly the per-time reachable-alphabet boundary word set used by the
Round-4 operational benchmark: at each layer independently allow any
reachable boundary symbol.  `P_T(L)` forgets all temporal correlations.

### 1.3 Output-dependent boundary processes

Round-4 environments are deterministic transducers
\(E=(Q,I,O,A,B,\eta,\omega,\nu,Q_0)\) with \(a=\omega(q,i)\),
\(q'=\eta(q,i,b)\), \(o=\nu(q,i,b)\) (causal timing; \(a\) is emitted before
the current output \(b\)).  They are the output-dependent boundary processes of
this lane.

- If \(\eta(q,i,b)=\eta_0(q,i)\) is independent of \(b\) (**feedback-free**),
  the emitted boundary-input streams depend only on \(q_0\) and the external
  input word; define \(L(E)\) as that set of streams.
- In general, define the **region-relative emitted boundary language**
  \[
  L(R,E)=\{a_0\cdots a_{k-1}:
  \exists s_0\in S_0,\ q_0\in Q_0,\ i_0\cdots i_{k-1}\in I^k
  \text{ whose coupled }R\otimes E\text{ trajectory emits }a_0\cdots a_{k-1}\}.
  \]
- Define the coupled per-time reachable alphabets
  \[
  A_t(R,E)=\{a\in A:\exists (s,q)\in\mathrm{Reach}_t(R,E),\
  \exists i\in I,\ \omega(q,i)=a\}
  \]
  and \(P_T(R,E)=\prod_{0\le t<T} A_t(R,E)\) (prefix closure).  Every stream
  in \(L(R,E)\) has \(t\)-th symbol in \(A_t(R,E)\), hence
  \(L(R,E)\cap A^{\le T}\subseteq P_T(R,E)\).

`core.coupled_emitted_words`, `core.coupled_per_time_alphabets`, and
`core.coupled_infinite_reachable_alphabets` compute these exactly from the
coupled product `couple(R,E)`.

## 2. Trace-restricted validity, quotient, and exact minimal realization

Fix a region \(R=(S,A,B,\delta,\lambda,S_0)\), prefix-closed \(L\subseteq A^*\),
and horizon \(T\) (for stationary semantics omit \(T\) and quantify over all
words in \(L\)).

### 2.1 Validity

A **layered trace-restricted replacement** \(R'\) with initial map
\(\rho_0:S_0\to U_0\) is **\(L_T\)-valid** iff for every \(s_0\in S_0\) and
every word \(w=a_0\cdots a_{k-1}\in L_T\),
\[
\lambda'_{k-1}(\cdots\lambda'_0(\rho_0(s_0),a_0)\cdots,a_{k-1})
=
\lambda(\cdots\lambda(s_0,a_0)\cdots,a_{k-1})
\]
(interpreting the left side through the layered transitions).  A stationary
replacement \(R'\) with initial map \(\rho_0:S_0\to S_0'\) is **\(L\)-valid**
iff the analogous equality holds for every \(w\in L\).  This is the exact
deterministic boundary-output semantics (observation map \(\nu(a,b)=b\)).  If
an observation map \(\nu:A\times B\to O\) is declared, replace equality of
output symbols by equality of \(\nu(a_t,b_t)\) at every step; the proofs below
use only deterministic propagation and are unchanged.  This lane's exact
fixtures use full boundary-output observation.

For an output-dependent environment \(E\) with observation \(\nu(q,i,b)\),
validity is the Round-4 external-observation equality
(`core.coupled_layered_validity`, `core.coupled_stationary_validity`); the
relationship to trace-restricted validity is Theorem 4 below.

### 2.2 Trace-restricted contextual quotient of \(R\)

Let \(D_L=\{s\in S:\exists s_0\in S_0,\exists w\in L:\delta(S_0,w)=s\}\) be
the set of \(L\)-reachable region states.  A **trace-restricted contextual stationary
quotient** (the trace-language analogue of the Round-4 contextual quotient)
is a partition \(\pi:D_L\to Q'\) and a total Mealy machine
\(R'=(Q',A,B,\delta',\lambda',\pi(S_0))\) such that for every reachable pair
\((s,q)\) in the product of \(R\) with a deterministic generator for \(L\), every
enabled symbol \(a\) after a prefix reaching \(s\), the output
\(\lambda(s,a)\) and successor class \(\pi(\delta(s,a))\) are independent of
the representative state in the class and match \(\lambda'(\pi(s),a)\) and
\(\delta'(\pi(s),a)\).  Equivalently, it is a homomorphism on all \(L\)-tested
state-symbol pairs; untested pairs (never enabled at an \(L\)-reachable
occurrence) impose no constraint.  The **trace-restricted contextual layered quotient**
is the free-clock analogue with partitions \(\pi_t\) of the layer-\(t\)
reachable region states and transition constraints between layers \(t\) and
\(t+1\).

The full-interface Mealy quotient (`minimize_mealy`) imposes the same
congruence on **all** state-symbol pairs; it is a special (finer) case.

### 2.3 Exact minimal realization

Define
\[
C_T^{\mathrm{arb}}(R\mid L)=\min_{\text{\(L_T\)-valid layered }R'}
\left\lceil\log_2\max_t n_t(R',L)\right\rceil,
\]
\[
C^{\mathrm{arb}}(R\mid L)=\min_{\text{\(L\)-valid stationary }R'}
\left\lceil\log_2 n(R',L)\right\rceil,
\]
and analogously \(C_T^{\mathrm{quot}},C^{\mathrm{quot}}\) over valid
trace-restricted quotients, with table-state costs also reported.  The identity
region \(R\) viewed as a layered or stationary machine is always valid on
every \(L\), so the minimum is attained at \(\le |S|\) states per layer.

Every valid trace-restricted quotient is a valid arbitrary replacement with the
same reachable state count, hence
\[
C_T^{\mathrm{arb}}(R\mid L)\le C_T^{\mathrm{quot}}(R\mid L),\qquad
C^{\mathrm{arb}}(R\mid L)\le C^{\mathrm{quot}}(R\mid L).
\tag{1}
\]
The inequality can be strict in general because quotients are constrained to
be images of \(R\)'s states, whereas arbitrary replacements may emit different
interface outputs on untested pairs, as in the Round-4 partial-observation
parity witness; in the 2-state temporal-correlation scan of §5 the inequality
is always equality (a negative result, not a general equality claim).

Equivalently, for finite horizon and a deterministic generator for \(L\),
let \(\mathcal{P}_t\) be the prefix occurrences of length \(t\) (a word
\(u\) together with the possible generator states after \(u\), grouped by
the declared initial region state).  A layered replacement is \(L_T\)-valid
iff there are layer maps \(\phi_t:\mathcal{P}_t\to U_t\) such that for
every occurrence \((s,q)\in\mathcal{P}_t\) and every enabled
\(a\in\mathrm{En}(q)\), \(\lambda_t(\phi_t(s,q),a)=\lambda(s,a)\) and
\(\phi_{t+1}(\delta(s,a),\mu(q,a))=\delta_t(\phi_t(s,q),a)\).
For the stationary mode the analogue is a deterministic simulation from the
reachable product pairs \((s,q)\) to replacement states preserving enabled
outputs and successors.  These are the exact finite constraints implemented by
`core.trace_restricted_valid_layered` and
`core.trace_restricted_valid_stationary`.

A valid layered realization can exploit **don't-cares**: if two prefixes
enable disjoint symbol sets, one state can serve both, or if a symbol is never
enabled for one prefix its output is unconstrained there.  Thus the canonical
equality-of-partial-residuals quotient is an upper bound on the exact minimum,
and general exact minimization is a minimum compatible closed-cover / partial
Mealy machine problem (NP-hard in general; Round-4 lane 2, Paull–Unger /
Pfleeger).  In this lane the exact values for the finite fixtures are computed
by exhaustive search over canonical prefix-state assignments (layered) and
over all total machines up to \(|S|\) states (stationary); the search is exact
for these finite fixtures, not an efficient general solver.

## 3. Theorems and proofs

### Theorem 1 (monotonicity under stream inclusion)

Let \(L_1,L_2\subseteq A^*\) be prefix-closed with \(L_1\subseteq L_2\).  Then
for every finite deterministic region \(R\), every horizon \(T\), and both
free-clock layered and stationary modes:
\[
C_T^{\mathrm{arb}}(R\mid L_1)\le C_T^{\mathrm{arb}}(R\mid L_2),\qquad
C^{\mathrm{arb}}(R\mid L_1)\le C^{\mathrm{arb}}(R\mid L_2),
\]
and likewise for \(C^{\mathrm{quot}}\) and for each layer-\(t\) minimum state
count (and therefore table-state minimum).  The same monotonicity holds for
coupled per-time alphabets \(A_t(R,E)\) under inclusion of emitted languages
when validity is trace-restricted.

**Proof.**  Fix any \(L_2\)-valid layered replacement \(R'\) with layer counts
\(n_t(R',L_2)\).  Since \(L_1\subseteq L_2\), \(R'\) is \(L_1\)-valid.  The set
of layer-\(t\) replacement states reachable under words in \(L_1\) is a subset
of those reachable under words in \(L_2\), so \(n_t(R',L_1)\le n_t(R',L_2)\)
for every \(t\).  Therefore
\[
C_T^{\mathrm{arb}}(R\mid L_1)
= \min_{R'\ \text{\(L_1\)-valid}} b(R',L_1)
\le \min_{R'\ \text{\(L_2\)-valid}} b(R',L_1)
\le \min_{R'\ \text{\(L_2\)-valid}} b(R',L_2)
= C_T^{\mathrm{arb}}(R\mid L_2),
\]
where the first inequality uses that the \(L_2\)-valid set is a subset of the
\(L_1\)-valid set, and the second uses pointwise non-increase of reachable
counts; the bit ceiling \(\lceil\log_2\max n_t\rceil\) is monotone.  For the
stationary mode the same argument applies to reachable replacement states.  For
quotients, valid quotients on \(L_2\) are valid on \(L_1\), and restricting the
quotient partition to \(D_{L_1}\subseteq D_{L_2}\) can only decrease the
number of classes/reachable states; the same chain of inequalities applies.
The layerwise/table-state statements are identical without the ceiling.
Exact finite verification: over all 25 prefix-closed sublanguages of
\(\{0,1\}^{\le2}\), all 196 inclusion pairs satisfy monotonicity for layered
arbitrary cost and layered quotient cost with 0 violations (§5.1). ∎

### Theorem 2 (per-time alphabet abstraction is an upper bound)

For every prefix-closed \(L\) and horizon \(T\),
\[
C_T^{\mathrm{arb}}(R\mid L)\le C_T^{\mathrm{arb}}(R\mid P_T(L)),\qquad
C_T^{\mathrm{quot}}(R\mid L)\le C_T^{\mathrm{quot}}(R\mid P_T(L)),
\]
and the same inequalities hold for stationary \(L\) versus the full product
schedule over its reachable per-time alphabets; for output-dependent \(E\) with
b-injective observation,
\[
C_T(R\mid E)=C_T^{\mathrm{arb}}(R\mid L(R,E))
\le C_T^{\mathrm{arb}}(R\mid P_T(R,E)).
\]

**Proof.**  \(L\cap A^{\le T}\subseteq P_T(L)\) by §1.2; apply Theorem 1.
The output-dependent sentence uses Theorem 4 below to identify
\(C_T(R\mid E)\) with the trace-restricted cost on \(L(R,E)\) and then applies
Theorem 1 to \(L(R,E)\subseteq P_T(R,E)\). ∎

Theorem 2 is the formal statement that the per-time alphabet abstraction can
only overestimate realization cost; it is strict on the correlated fixtures in
§4.

### Theorem 3 (when alphabet abstraction is exact)

Let \(L\) be prefix-closed and \(T\) a horizon.

1. **Structural exactness.**  If \(L\cap A^{\le T}=P_T(L)\) (the language has
   no temporal correlation beyond its per-time alphabets), then
   \[
   C_T^{\mathrm{arb}}(R\mid L)=C_T^{\mathrm{arb}}(R\mid P_T(L)),
   \qquad
   C_T^{\mathrm{quot}}(R\mid L)=C_T^{\mathrm{quot}}(R\mid P_T(L))
   \]
   for every region \(R\), because the two validity constraints are identical.
2. **Behavioral exactness.**  Even when \(L_T\subsetneq P_T(L)\), equality of
   costs holds if an optimal \(L\)-valid replacement (respectively quotient) is
   also \(P_T(L)\)-valid:
   \[
   C_T^{\mathrm{arb}}(R\mid L)=C_T^{\mathrm{arb}}(R\mid P_T(L))
   \quad\text{whenever some \(L\)-optimal \(R'\) is \(P_T(L)\)-valid,}
   \]
   and similarly for quotients.  A sufficient structural condition is that
   every added word in \(P_T(L)\setminus L\) induces the same residual output
   function at each layer as some allowed residual in \(L\), so the additional
   validity requirements add no new distinctions or compatibility conflicts.
   Conversely, if every optimal \(L\)-realization fails on some added word and
   all \(P_T(L)\)-valid realizations require strictly more states (certified by
   a conflict graph / exhaustive search at small \(T\)), the inequality is
   strict.
3. **Independent product processes.**  Let \(G=G_1\times\cdots\times G_m\) be
   the synchronous product over tuple alphabet \(A_1\times\cdots\times A_m\),
   with tuple language \(L(G)=\{(w_1,\ldots,w_m):w_j\in L(G_j)\}\).  Then
   \(A_t(L(G))=\prod_j A_t(L(G_j))\) and
   \[
   L(G)\cap A^{\le T}=P_T(L(G))
   \iff
   \forall j,\ L(G_j)\cap A_j^{\le T}=P_T(L(G_j)).
   \]
   Hence the alphabet abstraction is exact on a finite product iff it is exact
   on every factor; in particular, products of all-streams processes and
   products of deterministic per-time-singleton (periodic) processes are exact,
   while a product containing a temporally correlated constant-stream factor is
   not exact.
4. **Shuffle processes.**  For two prefix-closed languages over disjoint
   alphabets \(A_1,A_2\), their finite shuffle is
   \(L_1\shuffle L_2=\{w: w|_{A_1}\in L_1,\ w|_{A_2}\in L_2\}\).  Always
   \(L_1\shuffle L_2\subseteq P_T(L_1\shuffle L_2)\).  If every component is
   unconstrained (\(L_j=A_j^{\le T}\)), the shuffle is the full product
   \((A_1\cup A_2)^{\le T}\) and projection is exact.  If a component retains
   a temporal constraint (e.g. \(L_1\) is the constant-stream language over
   \(\{0,1\}\) and a padding component is unary full), the shuffle remains
   strict: for \(T=2\), \(01\in P_T(L)\) but \(01\notin L_1\shuffle L_2\).
   Heuristically, the component's own temporal constraint survives as a
   projection constraint and the union-alphabet projection loses it.  A
   complete iff classification for arbitrary asynchronous shuffles with
   time-varying per-occurrence schedules is not claimed here (open risk 4);
   the containment, the all-full exact case, and the strict constrained example
   are proved and checked.

**Proof.**  (1) is immediate: the valid replacement sets are the same.
(2) The \(P_T(L)\)-valid set is a subset of the \(L\)-valid set by Theorem 1;
if an \(L\)-optimal machine lies in the smaller set, the minimum over the
smaller set equals the minimum over the larger set.  (3) A product word
belongs to \(L(G)\) iff every coordinate word belongs to \(L(G_j)\); it belongs
to \(P_T(L(G))\) iff every coordinate at every time belongs to the coordinate's
per-time alphabet.  Hence the two sets are equal iff each coordinate equality
holds.  (4) Disjointness gives unique projections; membership in the shuffle is
exactly membership of both projections; the same coordinate argument applies
to per-time schedules, with padding components allowing symbols to appear at
all global times.  The \(T=2\) strict example is verified by
`checker.py::product_shuffle_report` (shuffle word count 11 vs projection 13;
`01` is the first projected word not in the shuffle). ∎

### Theorem 4 (feedback-free and output-dependent trace reduction)

Let \(E\) be a finite deterministic Round-4 environment, with interface
alphabets matching \(R\).

1. **Feedback-free reduction.**  If \(\eta(q,i,b)=\eta_0(q,i)\) is independent
   of \(b\), and the observation \(\nu(q,i,b)\) is injective in \(b\) for every
   \(q\in Q,i\in I\) (in particular full boundary observation \(\nu(q,i,b)=b\)),
   then for every \(R'\) and initial map,
   \[
   R'\text{ valid in }E
   \iff
   R'\text{ is \(L(E)\)-valid as a trace-restricted replacement},
   \]
   where \(L(E)=\{\omega(q_0,i_0)\cdots\omega(q_{t-1},i_{t-1}):
   q_0\in Q_0,\ q_{r+1}=\eta_0(q_r,i_r)\}\).  Consequently
   \(C(R\mid E)=C^{\mathrm{arb}}(R\mid L(E))\) in layered and stationary
   modes (and in any intrinsic cost convention for which valid sets coincide).
   Without injectivity of \(\nu\) in \(b\), trace-restricted \(b\)-validity
   implies validity in \(E\), so only \(C(R\mid E)\le
   C^{\mathrm{arb}}(R\mid L(E))\) is guaranteed.
2. **Output-dependent general reduction.**  For general (possibly feedback)
   \(E\), define \(L(R,E)\) as in §1.3.  If \(\nu(q,i,b)\) is injective in \(b\)
   for every \(q,i\), then
   \[
   R'\text{ valid in }E
   \iff
   R'\text{ is \(L(R,E)\)-valid},
   \]
   and hence \(C_T(R\mid E)=C_T^{\mathrm{arb}}(R\mid L(R,E))\),
   \(C(R\mid E)=C^{\mathrm{arb}}(R\mid L(R,E))\).  Consequently the coupled
   per-time alphabet abstraction is an upper bound:
   \(C_T(R\mid E)\le C_T^{\mathrm{arb}}(R\mid P_T(R,E))\).
3. **Feedback ignored is not an equivalent process.**  If feedback is present,
   the fixed language obtained by holding \(q\) fixed is not in general
   \(L(R,E)\); explicit fixture below differs at depth 2.  The region-relative
   language must be used.

**Proof of (2); (1) is the special case with \(L(E)=L(R,E)\).**
(\(\Rightarrow\)) Suppose \(R'\) is valid in \(E\).  Fix \(s_0\in S_0\),
\(q_0\in Q_0\), and an external input word \(i_0 i_1\cdots\).  Compare the
coupled trajectories of \(R\) and \(R'\) under the same external word.  At
\(t=0\) both environments are in \(q_0\) and emit the same
\(a_0=\omega(q_0,i_0)\), so \(R\) emits \(b_0\) and \(R'\) emits \(b'_0\).
Validity gives
\(\nu(q_0,i_0,b'_0)=\nu(q_0,i_0,b_0)\); injectivity in \(b\) gives
\(b'_0=b_0\), hence both environment states after the step are
\(q_1=\eta(q_0,i_0,b_0)\) (the same).  Inductively at time \(t\), both
environments are in the same \(q_t\), emit the same \(a_t\), the observation
equality and injectivity give \(b'_t=b_t\), and the next environment states
coincide.  Therefore the \(R\)-emitted boundary word is received by \(R'\)
open-loop and its output word equals \(R\)'s, so \(R'\) is \(L(R,E)\)-valid.
(\(\Leftarrow\)) Suppose \(R'\) is \(L(R,E)\)-valid.  Along the same coupled
\(R\)-trajectory, the emitted word \(w\in L(R,E)\); by induction at time \(t\),
\(R\) and \(R'\) have received the same prefix \(a_0\cdots a_t\) and are in the
corresponding states; \(L(R,E)\)-validity gives \(b'_t=b_t\); therefore
\(\nu(q_t,i_t,b'_t)=\nu(q_t,i_t,b_t)\) and \(q_{t+1}\) agrees, so \(R'\) is
valid in \(E\).  Since the valid replacement sets coincide, every cost minimum
coincides.  The inequality with \(P_T(R,E)\) is Theorem 1 and
\(L(R,E)\subseteq P_T(R,E)\) from §1.3. ∎

### Theorem 5 (when temporal correlations change quotient/replacement cost)

Let \(L\subsetneq P_T(L)\) have the same per-time alphabets as \(P_T(L)\).
Define the **required partial residual** at a prefix \(u\in L\) of length
\(t<T\): the partial map
\[
\rho_u(a)=\bigl(\lambda(\delta(S_0,u),a),\ \text{requirement at }ua\bigr)
\quad\text{for }ua\in L,
\]
undefined for \(a\notin A_t(L)\) after that occurrence.  Two prefix
occurrences can share a layered replacement state only if their required
partial residuals agree on every symbol enabled in both and their successor
requirements are served by the same next-layer state.  Under \(P_T(L)\) the
enabled symbol set at every prefix is the full per-time alphabet, so conflicts
that are invisible under \(L\) can become visible.

**Sufficient strictness conditions.**

- **(Replacement)** If two layer-\(t\) prefix occurrences are compatible under
  \(L\) (no common enabled symbol has different required output, and successor
  requirements are compatible) but become incompatible under \(P_T(L)\) (some
  added symbol \(a\in A_t(L)\) is enabled for both with different required
  outputs, or their successors conflict), and the minimum compatible cover /
  state count at layer \(t\) strictly increases, then
  \(C_T^{\mathrm{arb}}(R\mid L)<C_T^{\mathrm{arb}}(R\mid P_T(L))\).
- **(Quotient)** If two \(L\)-reachable region states can be merged in an
  \(L\)-restricted quotient because every conflicting state-symbol pair is
  temporally unreachable/tested only from a different generator state, but
  merging is impossible under \(P_T(L)\) because the added per-time symbols
  test a conflicting pair \((\lambda(s,a)\ne\lambda(s',a))\) or incompatible
  successors, then the minimum trace-restricted quotient state count is
  strictly smaller under \(L\) than under \(P_T(L)\).

**Explicit minimal fixture (`R_memory_coupling`).**  States \(\{0,1\}\), inputs
and outputs \(\{0,1\}\), initial \(0\),
\[
\delta(s,a)=a,\qquad
\lambda(s,a)=\begin{cases}1&(s,a)=(1,0)\\0&\text{otherwise.}\end{cases}
\]

| state | \(a=0\): next / out | \(a=1\): next / out |
|---|---|---|
| 0 | 0 / 0 | 1 / 0 |
| 1 | 0 / 1 | 1 / 0 |

- \(L_{\mathrm{const}}=\{0^k,1^k:k\ge0\}\) has
  \(A_t(L_{\mathrm{const}})=\{0,1\}\) for every \(t\), and
  \(P_T(L_{\mathrm{const}})=\{0,1\}^{\le T}\).
- Under \(L_{\mathrm{const}}\), the one-state machine
  \(\lambda'(0)=\lambda'(1)=0\), \(\delta'(0)=\delta'(1)=q\) is valid
  (constant streams emit only \(0\)'s on the diagonal).  Thus
  \(C^{\mathrm{arb}}(R\mid L_{\mathrm{const}})=0\) bits, and
  \(C_T^{\mathrm{arb}}(R\mid L_{\mathrm{const}})=0\) bits (exact witness
  \(n_t=[1,1,1]\) for \(T=2\)).
- Under \(P_T(L_{\mathrm{const}})=\{0,1\}^{\le T}\), at layer 1 the prefixes
  \(0\) and \(1\) reach R states 0 and 1; both enable \(a=0\) under the
  full alphabet, with required outputs
  \(\lambda(0,0)=0\ne1=\lambda(1,0)\).  Hence no one-state layered
  realization exists; the identity 2-state realization gives
  \(C_T^{\mathrm{arb}}=1\) bit, exact layered counts \([1,2,1]\) at \(T=2\).
  The checker's lower-bound witness records this conflict at
  `layer=1, symbol=0, prefixes (0,) and (1,)`.
- The trace-restricted quotient under \(L_{\mathrm{const}}\) merges R states
  0 and 1 into one class: the only conflicting pair is \((1,0)\), which is
  never enabled after any \(L_{\mathrm{const}}\) prefix reaching state 1
  (state 1 is reached only after `1`, where only another `1` follows).
  Under the full alphabet, \(\lambda(0,0)=0\ne1=\lambda(1,0)\) forbids the
  merge, so the full/trace quotient has 2 states / 1 bit.  Thus temporal
  correlation changes **both** replacement and trace-restricted quotient
  costs: state count 1 vs 2, bits 0 vs 1.
- The alphabet abstraction is strict here: \(0<1\) bits in both layered and
  stationary modes.

**Second fixture (`R_alternating`).**  The same region with the two-phase
alternating process \(L_{\mathrm{alt}}=\{\)prefixes of \(0101\ldots\) and
\(1010\ldots\}\) also has \(A_t=\{0,1\}\) for all \(t\), but the enabled
symbols at layer 1 are disjoint for the two prefixes (`0` enables only `1`,
`1` enables only `0`), and the required outputs can be served by one state
per layer; exact layered \(T=2,3\) cost is 0 bits, while stationary cost is
1 bit (2 states; no one-state output map can produce both the t=0 and later
phase outputs on input 0).  The projection \(P_T(L_{\mathrm{alt}})\) is full
and costs 1 bit layered and stationary.

**Exact projection despite correlation.**  The single periodic stream
\(L_{\mathrm{periodic}}=\{\)prefixes of \(0101\ldots\}\) is temporally
correlated but \(A_0=\{0\},A_1=\{1\},A_2=\{0\}\) are singletons, so
\(L=P_T(L)\) and projection is structurally exact.  Exact costs remain 0
bits layered and 1 bit stationary (the stationary machine still needs phase
memory; per-time alphabet abstraction cannot remove a phase that is already
encoded in the singleton record).  This shows temporal correlation alone is
not the obstruction; the obstruction is forgetting distinctions inside
per-time alphabets.

**Negative result on quotient-vs-replacement gap.**  Over all 25 prefix-closed
sublanguages of \(\{0,1\}^{\le2}\), for this 2-state region the exact minimal
layered arbitrary cost equals the exact layered trace-restricted quotient
state count in all 25 cases (0 strict quotient gaps).  Thus temporal
correlation alone did not produce a quotient-vs-replacement separation in this
finite family; separations require partial observation/don't-care semantics
(Round-4 witnesses) or larger state spaces.  The inequality (1) remains the
general proved statement.

## 4. Exact checker outputs and finite verification

All numbers below are reproduced by
`python3 -m experiments.round5_boundary_theory.checker` and
`pytest -q tests/test_round5_boundary_theory.py`; full machine-readable output
is `experiments/round5_boundary_theory/results.json`.

### 4.1 Main fixture costs (`R_memory_coupling`)

| process | schedule \(A_0,A_1,A_2\) | projection exact T2 | layered T2 bits | layered T3 bits | stationary bits | layered quotient T2 | stationary quotient |
|---|---|---:|---:|---:|---:|---:|---:|
| `constant_streams` | {0,1},{0,1},{0,1} | false | 0 ([1,1,1]) | 0 | 0 (1 state) | 0 (1 class) | 0 (1 class) |
| `all_streams` | {0,1},{0,1},{0,1} | true | 1 ([1,2,1]) | 1 | 1 (2 states) | 1 (2 classes) | 1 (2 classes) |
| `alternating_two_phases` | {0,1},{0,1},{0,1} | false | 0 ([1,1,1]) | 0 | 1 (2 states) | 0 | 1 |
| `periodic_alternating_phase0` | {0},{1},{0} | true | 0 | 0 | 1 (2 states) | 0 | 1 |

`constant_streams` and `all_streams` have identical per-time alphabets
\(\{0,1\}\) at every time but costs 0 vs 1 bits, both for arbitrary
replacements and trace-restricted quotients; this is the strict
predictability-substitutes-for-memory witness.  The full-interface quotient of
`R_memory_coupling` is 2 states / 1 bit (`minimize_mealy`).

The stationary exact search for `constant_streams` tests 4 possible one-state
output maps in canonical enumeration order and accepts the first candidate
(`machines_tested=1`, output constant 0); for `all_streams` no one-state map is
valid and the first valid 2-state witness is found at `machines_tested=87`
(`alternating_two_phases` and the periodic stream at 71); the explicit witnesses
are in `results.json`.

### 4.2 Exhaustive 25-language monotonicity/abstraction scan (horizon T=2)

All 25 prefix-closed sublanguages of \(\{0,1\}^{\le2}\) were checked with exact
layered arbitrary and layered quotient solvers:

- 196 inclusion pairs \((L_1\subseteq L_2)\): **0** monotonicity violations for
  arbitrary state counts/bits and quotient state counts/bits.
- Alphabet upper bound \(C(L)\le C(P_T(L))\): **0** violations for arbitrary
  and quotient costs.
- Strict alphabet abstraction in **8/25** languages (indices 9, 11, 14, 16,
  17, 19, 21, 23); exact cost equality in 17/25.
- Structural projection \(L=P_T(L)\) in **13/25** languages; **4/25**
  languages (`10,12,20,22`) have strict language inclusion \(L\subsetneq
  P_T(L)\) yet equal cost (behavioral exactness), e.g.
  \(L=\{\varepsilon,0,1,01\}\) (P adds \(11\) but the optimal realization
  remains valid; behavioral exactness is strictly weaker than structural
  exactness).
- \(C^{\mathrm{arb}}\le C^{\mathrm{quot}}\) in all 25; no strict quotient gap
  in this 2-state family (negative result).

### 4.3 Product and shuffle exactness checks

`product_theorem_violations: []` over: `full_full`, `periodic_pair`,
`periodic_full`, `const_const`, `const_full`, horizons T=2,3.  Product
projection is exact exactly when both factors are projection-exact:
- `full_full`, `periodic_pair`, `periodic_full` exact at T=2,3;
- `const_const`, `const_full` not exact at T=2,3 (factor `const` has
  per-time alphabets {0,1} and correlations).

Shuffle checks with disjoint alphabets:
- `full01_shuffle_fullx`: projection exact at T=2,3 (`shuffle_word_count =
  projection_word_count`).
- `const01_shuffle_fullx`: not exact at T=2,3; at T=2 word count 11 vs 13,
  first witness `01 ∈ P \ L_shuffle` (also at T=3 `001`).

### 4.4 Output-dependent feedback fixture

Environment `B_feedback_self_read_init_0_1`: states {0,1}, external input tick
`0`, emits \(a=q\), observes \(b\), updates \(q'=b\) (feedback from output).
Region `R_feedback_observer`: \(\delta(s,a)=a\),
\(\lambda(s,a)=a\lor s\), initial 0.

- Coupled emitted words up to T=3 are exactly prefixes of \(0^\infty\) and
  \(1^\infty\); all reachable coupled pairs satisfy the constant-stream
  invariant (checked on all reachable pairs of `couple(R,B)`).
- Coupled per-time alphabets: {0,1} at every layer T=3; infinite reachable
  alphabet {0,1}.  `P_T(R,E)` is the full binary language.
- Exact coupled cost: one-state stationary witness
  \(\lambda'(0)=0,\lambda'(1)=1\), self-loops, is valid for all finite words
  (`coupled_stationary_one_state_valid=True`), so `C(R|E)=0` bits (minimum
  possible since at least one state).  One-state-per-layer witnesses
  (\(\lambda'_t(a)=a\)) are valid for T=2,3, so layered cost is 0 bits.
- Trace-restricted cost on the actual emitted language \(L(R,E)\) is 0 bits
  (finite emitted trie T2/T3 and constant-stream generator stationary), equal
  to the coupled cost as Theorem 4 predicts (`b`-injective observation).
- Per-time alphabet abstraction upper bound
  \(C_T^{\mathrm{arb}}(R\mid P_T(R,E))\) is **1 bit** in layered T2/T3 and
  stationary (optimal 2 states, e.g. exact lower bound: at layer 1 prefixes
  `0` and `1` both enable input 0 with outputs \(\lambda(0,0)=0\ne1=
  \lambda(1,0)\)); strict overestimate 0 vs 1.
- Feedback-ignored check: with `R_memory_coupling`,
  `B_feedback_self_read_init1` (Q0={1}), coupled emitted words up to T=3 are
  `[(), (1,), (1,0), (1,0,1)]`, whereas holding \(q\equiv1\) (ignoring \(b\))
  gives `[(), (1,), (1,1), (1,1,1)]`; languages differ at depth 2.  Thus one
  cannot replace an output-dependent process by a fixed open-loop emission
  computed from its state set alone.

### 4.5 Distributional scope separation (exact `Fraction`)

Region `R_swapped_output`: two self-loop states; state 0 outputs \(1-a\),
state 1 outputs \(a\).

- Under i.i.d. uniform inputs at horizons T=2,3, both states induce the
  uniform distribution over \(\{0,1\}^T\): `distributions_equal=true`,
  total variation `0`, all probabilities equal \(2^{-T}\) (exact Fractions).
- Under deterministic input \(0^T\), state 0 outputs \(1^T\) and state 1
  outputs \(0^T\): distributions differ, total variation `1`.
- Under the constant-stream law with weight \(1/3\) on \(0^3\) and \(2/3\) on
  \(1^3\), state 0 puts \(2/3\) on \(1^3\) and \(1/3\) on \(0^3\); state 1 puts
  \(1/3\) on \(1^3\) and \(2/3\) on \(0^3\); total variation `1/3`.
- Pointwise trace semantics distinguishes the two states on every
  deterministic input word (outputs are complements), while the i.i.d. fair
  distributional semantics identifies them.  Thus distributional equality is
  law-dependent and strictly coarser than exact pointwise validity.

## 5. Distributional and probabilistic extensions (scope limits)

The exact theory of Sections 2–4 is pointwise deterministic: validity requires
output equality on every stream in \(L\).  Extensions must declare a law or
kernel; the following cautions are part of the claim boundaries, not proved
theorem extensions here:

1. **Input-law distributional semantics.**  If validity is equality of output
   **distributions** under a fixed finite input law \(\mu_T\) rather than
   pointwise equality on all streams, then:
   - exact pointwise equality implies distributional equality for every law
     (forward direction only);
   - the converse fails (exact rational `R_swapped_output` witness §4.5);
   - set inclusion \(L_1\subseteq L_2\) does not give monotonicity of
     distributional cost unless the laws are compatible on \(L_1\) (e.g. the
     restriction of \(\mu_2\) to \(L_1\) equals \(\mu_1\), or the law change is
     handled by a declared comparison order); changing the law can change the
     equivalence relation and cost even on a fixed language;
   - if a distributional problem is declared, the minimum is over machines
     matching distributions, which is a different intrinsic class and is not
     bounded by our trace-restricted pointwise minimum in either direction
     without a bridge.
2. **Stochastic boundary generators/transitions.**  With probabilistic
   transitions or outputs, equality of trace distributions does not give a
   well-defined deterministic successor class on distributional residuals;
   lumpability / probabilistic bisimulation (Larsen–Skou) or weighted
   automaton realization theory is needed for an exact state bound.  No
   \(\lceil\log_2(\#\text{distributional residuals})\rceil\) formula is
   claimed.  Approximate metrics (TV/KL/error-bounded) are tolerance- and
   horizon-dependent and have no exact persistent-bit minimum as defined here.
3. **Reachability/support.**  Zero-probability events, support changes under
   feedback, and initial distributions alter the reachable set; deterministic
   reachability arguments (and the fixed-q lower bound inherited from Round 3)
   require explicit support/reachability assumptions in a stochastic model.
4. **What is implemented exactly here.**  Only deterministic trace semantics
   and exact rational input-law output distributions for deterministic regions
   (`core.iid_word_distribution`, `core.output_word_distribution`,
   `core.distributions_equal`, `core.distribution_total_variation`).  No
   stochastic transition implementation or probabilistic model checker is
   claimed.

## 6. Prior work and novelty note (lane 9 owns the full audit)

The deterministic ingredients are classical or closely related prior art:
finite automata/regular trace languages and residual/Myhill–Nerode
minimization; partial/incomplete sequential machine minimization with
don't-cares (Paull–Unger 1959; Pfleeger 1973; NP-hard closed cover);
context-constrained/modular minimization (Graf–Steffen–Lüttgen 1996;
Bustan–Grumberg 2001); supervisory control under partial observation; trace
languages/input-process-constrained minimization; probabilistic bisimulation
and lumpability (Larsen–Skou 1991); automata over infinite words.  The
product/shuffle projection characterization is a straightforward language
factorization plus a strict shuffle example.  The narrow lane-3 addition is:
exact definitions of trace-restricted quotient/minimal realization under the
Round-4 replacement/cost convention, monotonicity and alphabet-abstraction
upper-bound theorems with explicit finite verification, the minimal finite
temporal-correlation/feedback fixtures, and the exact deterministic versus
distributional separation.  Nothing here should be cited as a new general
complexity theorem or algorithmic advance without the lane-9 primary-source
audit.

## 7. Reproduction, files, and open risks

```bash
python3 -m experiments.round5_boundary_theory.checker
python3 -m pytest -q tests/test_round5_boundary_theory.py
```

Files:

- `experiments/round5_boundary_theory/__init__.py`
- `experiments/round5_boundary_theory/core.py`: trace generators, projection,
  exact layered/stationary validity, exact finite minimization/quotient
  solvers, product/shuffle helpers, coupled environment helpers, rational law
  distributions.
- `experiments/round5_boundary_theory/fixtures.py`: `R_memory_coupling`,
  `R_feedback_observer`, `B_feedback_self_read`, `R_swapped_output`, process
  library, fixture tables.
- `experiments/round5_boundary_theory/checker.py`: deterministic exact checker;
  writes `results.json`.
- `experiments/round5_boundary_theory/results.json`: exact outputs (JSON;
  canonical payload hash recorded in `_meta`).
- `experiments/round5_boundary_theory/claims.tsv`, `notes.md`.
- `tests/test_round5_boundary_theory.py`: exact tests for definitions,
  monotonicity, alphabet upper bounds, product/shuffle exactness, both
  fixtures, quotients, and distributional separation.

**Open risks / questions.**

1. General exact trace-restricted minimization with don't-cares is a minimum
   compatible closed cover (NP-hard per Round-4 lane 2); the exact solver here
   is exhaustive over small fixtures, not a polynomial algorithm or a general
   SAT/SMT implementation.  No general hardness reduction is claimed in this
   lane.
2. The feedback reduction theorem requires observation injectivity in \(b\) for
   each fixed \((q,i)\) (full boundary observation is the main case).  For
   coarsened observations with feedback, validity can be weaker than
   trace-restricted \(b\)-matching, and the fixed-\(q\) / open-loop language
   can diverge; only the inequality direction and explicit caveat are given.
3. Temporal correlation alone did not produce a strict trace-quotient vs
   arbitrary-replacement gap in the 2-state 25-language family; strictness is
   inherited from Round-4 partial-observation/don't-care witnesses, not newly
   exhibited with correlations.  Larger correlated regions may yield strict
   gaps; not searched here.
4. Shuffle exactness is fully characterized for the product theorem; for
   arbitrary asynchronous shuffles with time-varying per-occurrence schedules
   only the containment and sufficient exact/full-component cases plus strict
   examples are stated, not a complete iff for every asynchronous component
   automaton.
5. Probabilistic/stochastic transitions and approximate equivalence are only
   separated and cautioned; no exact lumpability checker or stochastic minimal
   realization solver is implemented.  The rational examples use deterministic
   region dynamics under input laws.
6. Cost units are persistent bits/table states only; interface/encoder/program
   bits and runtime are not charged here.  Results must not be compared to
   amortized program thresholds (lane 1/2) or tensor rank without a declared
   bridge.  Environment states are free per Round-4 convention; a deployment
   charging them would recompute costs.
7. Novelty is narrow and provisional pending lane-9 source audit.
