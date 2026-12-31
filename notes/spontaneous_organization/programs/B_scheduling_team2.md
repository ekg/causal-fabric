# Lane B, Team 2 — Scheduler information and causal-history equivalence

Independent theory note for the Spontaneous Organization program.
Additive artifact; no experiment/code/data files are changed by this note.
All exact tiny-world numbers and the path-6 trace-quotient numbers below were
recomputed for this note by ephemeral exact-`Fraction` enumeration (no files
written; scope and commands recorded in §9). Novelty is not claimed: trace
theory, fair-SCC/absorption theory, KL control cost and linear-extension
counting are established literature; the work here is an organization-specific
synthesis, a small set of exact boundary counterexamples, and a candidate
theorem with explicit weakest hypotheses (§6–§8).

*Eighth-auditor correction (current edit): the \(L\log_2|A|\) forcing-cost
bound in Lemma 3.3(3) and §7.1 is valid only for baselines with per-step
probability at least \(1/|A|\) (e.g. \(P_E\), specialized form \(L\log_2 M\le
L\log_2|A|\)), not for arbitrary full-support baselines. Remark 3.3a gives
the corrected \(q_{\min}\)-bounds and the exact one-step counterexample
\(A=\{a,b\}\), \(Q(a)=1/4\), \(Q(b)=3/4\). The general binary-event bound
\(D_{\mathrm{KL}}(P_\sigma\Vert P)\ge d_2(p\Vert q)\) is unchanged and remains
separate from a.s.-success equivalence.*

## 0. Orientation record (AGENTS.md / DIRECTION.md)

1. **Conceptual question.** Under what conditions does a world of locally
   interacting, initially interchangeable components produce persistent,
   differentiated, cumulative organization that becomes necessary for its own
   existence — and what must its causal fabric supply? This lane asks the
   scheduler-information and causal-history part: what changes when histories
   that differ only by the order of independent local events are identified,
   what scheduler information is needed to select organized histories, and when
   do fairness conditions substitute for scheduler information.
2. **Alternatives, competing formulations, assumptions.** Apparent organization
   can be an artifact of (i) counting linearizations instead of causal histories,
   (ii) choosing a history law (uniform maximal words, uniform traces, uniform
   enabled events, uniform enabled sites, local rates) whose weighting favors
   organized histories, (iii) a scheduler with hidden information, (iv) fairness
   assumptions that silently require recurrence of one-shot opportunities or
   ignore terminal failures, or (v) a supplied causal order/site structure. We
   assume only finite event worlds with one-site writes, no global clock, and
   goal predicates supplied by the evaluator; finite reachability of an absorbing
   goal is declared as a *specialization* of sustained organization, not as a
   definition of it (§7.1, §10).
3. **Advance, boundary, failure.** Advance: a sound causal-history quotient for
   event worlds, exact relations among five history laws, scheduler-information
   inequalities relative to those laws, exact counterexamples showing where
   linearization counts distort rarity and where fairness fails, and a
   candidate finite equivalence between zero scheduler information, endogenous
   a.s. organization and Gouda-fair robustness. Boundary: failure of the
   equivalence when finiteness, absorbingness, full support, finite-run fairness
   or the right fairness granularity is dropped. Failure: treating word counts
   as physical uncertainties, treating fairness as sufficient for one-shot
   opportunities, or replacing organization by a single scalar.
4. **Avoiding count/checklist progress.** Exact word/class counts below are
   diagnostics of the theory, not progress measures. The conceptual output is
   the distinction between word rarity, causal-history rarity and scheduler
   control cost, plus the delineation of when fairness can carry organization
   without scheduler information.
5. **Unresolved / redirection.** Finite reachability is only a proxy for
   sustained organization; self-maintenance/repair closure, infinite/growing
   worlds, trace-level scheduler policies, coding-dependent policy complexity,
   and non-absorbing organization sets remain open (§10). The path-6 facts
   redirect attention from "how many length-5 schedules succeed" to *which
   causal-history weighting* a claimed probability or fairness class encodes.

## 1. Finite event worlds and the causal-history quotient

### 1.1 Event worlds

**Definition 1.1 (finite event world).** A finite event world is
\(W=(X,x_0,A,\mathrm{En},\delta,s)\) where:

- \(X\) is a finite state set and \(x_0\in X\) is the initial state;
- \(A\) is a finite event-label set and \(s:A\to S\) assigns each event a site
  \(s(a)\in S\) (sites are labels, not an assumed graph/metric);
- \(\mathrm{En}(x)\subseteq A\) is the set of events enabled at \(x\);
- \(\delta:X\times A\to X\) is defined exactly on \(\{(x,a):a\in\mathrm{En}(x)\}\).

A *schedule* is a word \(w=a_1\cdots a_L\) with \(a_i\in\mathrm{En}(x_{i-1})\),
\(x_i=\delta(x_{i-1},a_i)\). It is *complete* (maximal) if
\(\mathrm{En}(x_L)=\varnothing\). Let \(H\) be a declared finite set of legal
histories: either all complete words or \(H_L=\{w\in A^L: w\text{ is legal}\}\). Event labels may recur in a word; poset nodes below are *occurrences*
\((a,k)\) (Mazurkiewicz §1.6). A *goal* is a set \(G\subseteq X\) supplied by the
evaluator; "organization reached" means \(x_L\in G\) (or the history visits
\(G\)). This is a reachability proxy; persistence requires more (§7.1, §10).

*Footprint convention.* A rule has a read set \(\mathrm{rd}(a)\subseteq S\), a
single write site \(s(a)\), and depends only on those coordinates; a
*footprint-independent* pair has distinct write sites with
\(s(a)\notin \mathrm{rd}(b)\cup\{s(b)\}\) and
\(s(b)\notin \mathrm{rd}(a)\cup\{s(a)\}\). Read–read overlap is allowed.
Under this convention footprint independence implies local commutation in
Lemma 1.1 (cf. Clarke–Grumberg–Minea–Peled 1999, §3, p. 281: enabledness +
commutativity).

### 1.2 Local independence, traces and causal posets

**Definition 1.2 (commutation and global independence).** Events \(a,b\in
\mathrm{En}(x)\) *commute at \(x\)* iff \(a\ne b\), both two-step orders are
defined, and
\[
\delta(\delta(x,a),b)=\delta(\delta(x,b),a),\qquad
b\in\mathrm{En}(\delta(x,a)),\quad a\in\mathrm{En}(\delta(x,b)).
\]
The *operational independence relation* \(I_W\subseteq A\times A\) consists of
pairs \(a\ne b\) that commute at every reachable state at which both are
enabled. Its complement is the dependence relation \(D_W\). This is the
maximal sound commutation relation for the world; coarser syntactic choices
(e.g. "different sites") may be unsound (Counterexample T6, §4.4).

**Definition 1.3 (trace, causal poset, linearization count).** Define
\(\equiv_I\) as the least congruence on \(A^*\) with \(ab\equiv_I ba\) for all
\((a,b)\in I_W\) (Mazurkiewicz, eq. (1.4)). The class \([w]\) is a *trace* or
*causal history*. Its *causal poset* \(P(w)=(\mathrm{Occ}(w),\le_w)\) has nodes
the occurrences \((a,k)\) of letters in \(w\), ordered by the transitive
reflexive closure of occurrences constrained by \(D_W\) (the dependence graph;
Mazurkiewicz §1.4, §1.6). The *linearization count* is
\(\lambda(\tau)=|\{u\in H:[u]=\tau\}|\) for the declared finite history set
\(H\).

**Lemma 1.1 (trace soundness; representatives are linear extensions).** *If
\(I_W\) is the operational commutation relation of Def. 1.2, then every word in
a trace \(\tau\) is legal, has the same length, the same event-label multiset,
the same endpoint, and the same goal status; if moreover the world terminates
on the relevant histories, enabled-event sets at the endpoint depend only on
\(\tau\). Every linear extension of \(P(\tau)\) is a legal representative, so
\(\lambda(\tau)=|\mathrm{Lin}(P(\tau))|\).*

*Proof.* An adjacent swap of \(I_W\)-independent enabled events at a reachable
state is legal and endpoint-preserving by Def. 1.2; induction over the
sequence of swaps (Mazurkiewicz eq. (1.4)) proves endpoint and goal invariance.
Mazurkiewicz Proposition 1.6.3/1.6.4 and Theorem 1.6.5 identify representatives
of a trace with all linear extensions of its occurrence order and identify that
order with the dependence graph's transitive closure. \(\square\)

Mazurkiewicz also proves the trace monoid is isomorphic to the monoid of
dependence graphs (Theorem 1.4.8), and defines the occurrence ordering as the
intersection of the linear orderings of all representatives (eq. (1.38)).
Thus a trace is exactly a causal poset up to isomorphism; its linearizations
are its maximal chains in the prefix order.

**Remark 1.2 (conflict is not commutation).** If a proposed independence
relation is not verified by enabledness+commutativity, the quotient in Lemma
1.1 is unsound: T6 gives two events at distinct sites, both enabled in both
orders, with different endpoints. Where events disable one another, the causal
object must retain conflict/choice, not just a dependence poset; event
structures (Nielsen–Plotkin–Winskel 1981) or the state-indexed concurrent-system
framework of Abbes (2022, §2.2) are the appropriate non-abelian models. We do
not assume global commutativity.

**Remark 1.3 (abelian networks as the fully commutative regime).** Bond and
Levine (2016) formalize processors whose output is independent of input order
(Definition 2.1) and networks of such processors (Definition 2.2); local
abelianness implies global abelianness when halting (Lemma 4.7), all complete
legal executions have the same odometer/local runtimes (Theorem 4.6), and
same-count words act identically (Lemma 4.2). Their least-action principle
(Lemma 4.3) and halting dichotomy (Lemma 4.4) describe the extreme case in
which the causal-history quotient collapses to event counts/multisets. Our
finite event world is more general; Lemma 1.1 recovers linearization invariance
in the commuting regime, and path-6 is only partially commuting (§4.3).

## 2. Laws on histories

For a declared finite history set \(H\) with trace quotient \(T=H/{\equiv_I}\),
define the following laws (all are order-only; none introduces a global
clock):

- **Word-uniform \(P_W\):** uniform on \(H\). (For complete words of variable
  length this weights all maximal words equally; uniform on fixed-length words
  is a different law. The stopping convention is part of the law.)
- **Trace-uniform \(P_T\):** uniform on \(T\). This weights causal histories
  equally, independent of their number of linearizations. It is the finite
  analogue of giving equal weight to traces (cf. Abbes 2022: the uniform
  memoryless measure on infinite trace boundaries "gives equal weight to all
  infinite traces"; Abbes–Mairesse 2015).
- **Enabled-event \(P_E\):** at every state choose \(e\in\mathrm{En}(x)\)
  uniformly; stop when \(\mathrm{En}(x)=\varnothing\). Thus
  \(P_E(w)=\prod_{j=0}^{L-1}1/|\mathrm{En}(x_j)|\).
- **Enabled-site \(P_S^{\mathrm{en}}\):** choose uniformly among sites
  \(s\) with \(\mathrm{En}_s(x)\ne\varnothing\), then uniformly among
  \(\mathrm{En}_s(x)\) (an explicit intra-site tie-break; other tie-breaks give
  other laws). This is driven by *enabled* sites.
- **All-site / fully asynchronous \(P_S^{\mathrm{all}}\):** choose uniformly
  among all sites \(S\); if \(\mathrm{En}_s(x)=\varnothing\), stutter. This is
  the usual fully asynchronous cellular-automaton convention (one cell chosen
  uniformly among all cells; Fatès 2014, §2.1), and differs from
  \(P_S^{\mathrm{en}}\) when some sites are disabled.
- **Local rate law \(P_{\mathrm{race}}(r)\):** assign weights
  \(r_e(x)>0\) to \(e\in\mathrm{En}(x)\) and pick \(e\) with probability
  \(r_e/\sum_{e'}r_{e'}\). Uniform rates give \(P_E\); site rates with an
  intra-site tie-break give \(P_S^{\mathrm{en}}\). This is the embedded jump
  chain of independent exponential clocks if clocks are supplied (Gillespie
  1977), but only the next-event kernel is used here.
- **Scheduler policy \(P_\sigma\):** a history-dependent kernel
  \(\sigma(e\mid h)\) supported on \(\mathrm{En}(x(h))\). Deterministic
  policies put probability 1 on one event per history. \(P_E\) is the
  zero-information baseline policy.

Comparing exact numbers across these laws is the point of §4:
"uniform histories", "uniform enabled events", "uniform sites" and "local
rates" are distinct probability models, and a rarity claim is undefined until
one is named. Stochastic population protocols make the contrast explicit:
pairwise fair schedules are replaced by a uniform random choice of pairs
(Angluin–Aspnes–Eisenstat–Ruppert 2007, §2.1); and in asynchronous cellular
automata the update scheme can qualitatively change behavior (Schönfisch–de
Roos 1999; Fatès 2014).

## 3. Linearization counts, rarity and scheduler information

### 3.1 Exact word/trace/enabled-event relations

**Lemma 3.1 (word–trace comparison and the \(M\)-bound).** *Let \(H\) be a
finite union of trace classes and let \(\Gamma\subseteq T\) be a trace-invariant
goal event. Suppose \(1\le\lambda(\tau)\le M\) for all \(\tau\in T\). Then*
\[
P_T(\Gamma)/M\;\le\;P_W(\Gamma)\;\le\;M\,P_T(\Gamma).
\]
*Consequently \(|\log_2 P_W(\Gamma)-\log_2 P_T(\Gamma)|\le\log_2 M\). If
histories have length at most \(L\), one may take \(M=L!\).*

*Proof.* \(P_W(\Gamma)=\sum_{\tau\in\Gamma}\lambda(\tau)/\sum_{\tau\in T}\lambda(\tau)\)
and \(P_T(\Gamma)=|\Gamma|/|T|\). Bounding numerator and denominator by
\(1\) and \(M\) gives the inequalities. \(\lambda(\tau)\) is at most the
number of orderings of \(L\) occurrences, \(L!\). \(\square\)

The bound is a worst-case guarantee; the distortion can be much larger in
bits when \(M\) grows with \(L\), and can saturate at a constant probability
for one law while decaying exponentially for another (T1, §4.1). Exact
computation of \(\lambda\) from a poset is #P-complete in general (Brightwell
and Winkler 1991; survey version 1992), so trace-uniform laws are not generally
sampled by counting linearizations; one needs valence/weighting or rejection
methods. Also note that counts of words can be exponentially larger than
counts of traces: \(n\) commutative one-step transitions produce \(n!\)
interleavings and only \(n+1\) states in the partial-order-reduction picture
(Clarke et al. 1999, §3, p. 281; Peled 1993).

**Lemma 3.2 (enabled-event trace weight).** *If every representative \(w\in
[w]\) of a length-\(L\) trace has the same sequence of enabled-set sizes
\((n_0(w),\dots,n_{L-1}(w))=(n_0(\tau),\dots,n_{L-1}(\tau))\), then*
\[
P_E(\tau)=\frac{\lambda(\tau)}{\prod_{j=0}^{L-1} n_j(\tau)}.
\]
*In particular, if \(m\) events are enabled initially and every event remains
enabled until it executes once, then \(n_j=m-j\) and
\(P_E(\tau)=\lambda(\tau)/(m)_L\) with \((m)_L=m!/(m-L)!\).*

*Proof.* Every representative has probability \(1/\prod_j n_j\); there are
\(\lambda(\tau)\) representatives. The remaining claim substitutes
\(n_j=m-j\). \(\square\)

Lemma 3.2 explains exactly when enabled-event sampling is linearization-
weighted: only when the enabled-set-size profile is trace-invariant. With
conflicts (events disabling others) this fails. Path-6 at length 5 is a
concrete finite case where \(P_E\) is not proportional to \(\lambda\) (§4.3).

### 3.2 Scheduler information: three distinct costs

For a law \(P\) on \(H\) and goal event \(\Gamma\subseteq H\), define the
*selection information*
\[
I_{\mathrm{sel}}(\Gamma;P):=-\log_2 P(\Gamma)\in[0,\infty]
\]
(\(0\) if \(P(\Gamma)=1\), \(\infty\) if \(P(\Gamma)=0\)). This is the
information required to single out a goal event from the baseline law, not an
information rate over a trajectory. For a scheduler policy \(\sigma\) with
\(P_\sigma\ll P\), define its *expected KL control cost*
\[
C_{\mathrm{KL}}(\sigma;P):=\mathbb{E}_{P_\sigma}\!\left[
\sum_{t}\log_2\frac{\sigma(e_t\mid h_{<t})}{P(e_t\mid x_{t-1})}\right]
=D_{\mathrm{KL}}(P_\sigma\Vert P).
\]
For a history-dependent baseline replace \(P(e_t\mid x_{t-1})\) by
\(P(e_t\mid h_{<t})\); the state-based laws used below are the special case
where the conditional depends only on the current state.
The per-step KL form is the discrete-time KL control cost of Todorov (2009,
eq. (2)); the information-theoretic control bound of Touchette and Lloyd
(2000, Theorem 2, eq. (3)) gives the analogous closed-loop entropy inequality
\(\Delta H_{\mathrm{closed}}\le\Delta H_{\mathrm{open}}+I(X;C)\). A third,
different resource is *policy description complexity*: the number of bits to
specify \(\sigma\) in a declared code/class (e.g. a table of actions per
state). Coding-dependent and not equal to either quantity above.

**Lemma 3.3 (KL/selection bound and reachability equivalence).** *Let \(P\)
have full support (not necessarily uniform) on enabled events at every
reachable state (e.g. \(P_E\) or \(P_{\mathrm{race}}\)), and let \(\Gamma\) be
a goal event with \(q:=P(\Gamma)>0\) (the boundary \(q=0\) is handled in item
4).*

1. *For every policy \(\sigma\) with \(P_\sigma(\Gamma)=1\) (i.e. \(\sigma\)
   organizes almost surely),
   \(D_{\mathrm{KL}}(P_\sigma\Vert P)\ge -\log_2 P(\Gamma)=I_{\mathrm{sel}}(\Gamma;P)\),
   with equality iff \(P_\sigma=P(\,\cdot\mid\Gamma)\) (the right side is
   \(\log_2(1/q)\) with \(q=P(\Gamma)\), not \(\log_2(1/p)\)). More
   generally, for every policy \(\sigma\) with
   \(p:=P_\sigma(\Gamma)\in[0,1]\),
   \[
   D_{\mathrm{KL}}(P_\sigma\Vert P)\ge
   d_2(p\Vert q):=p\log_2\frac{p}{q}+(1-p)\log_2\frac{1-p}{1-q},
   \]
   with \(0\log_2 0=0\) and extended-real conventions for \(q\in\{0,1\}\)
   (if \(q=0<p\), or \(q=1>p\), the right side is \(+\infty\)). The a.s. bound
   is the special case \(p=1\), giving \(\log_2(1/q)\); it does not hold with
   right side \(I_{\mathrm{sel}}\) for \(p<1\) (e.g. at \(p=q<1\),
   \(d_2(p\Vert q)=0\), attained by \(\sigma=P\)).*
2. *The minimum of \(D_{\mathrm{KL}}(P_\sigma\Vert P)\) over policies with
   \(P_\sigma(\Gamma)=1\) is attained and equals \(I_{\mathrm{sel}}(\Gamma;P)\),
   attained by \(P_\sigma=P(\,\cdot\mid\Gamma)\) (absolute continuity holds
   because \(P\) has full support). This minimum is conditional on the
   almost-sure forcing constraint \(P_\sigma(\Gamma)=1\); it does not assert
   that the baseline \(P\) itself organizes almost surely.*
3. *There exists a policy with \(P_\sigma(\Gamma)=1\) and finite
   \(C_{\mathrm{KL}}\) iff \(\Gamma\) is reachable from \(x_0\). Moreover, any
   reachable witness history \(h\) of length \(L\) gives a deterministic policy
   with \(C_{\mathrm{KL}}=-\log_2 P(h)\le L\log_2(1/q_{\min}(P))\), where
   \(q_{\min}(P)>0\) is the minimum positive one-step conditional probability
   of \(P\) defined in Remark 3.3a. For \(P_E\),
   \(q_{\min}(P_E)=1/M\ge1/|A|\) with
   \(M:=\max_{x\text{ reachable},\,\mathrm{En}(x)\ne\varnothing}|\mathrm{En}(x)|\le|A|\),
   so \(L\log_2 M\le L\log_2|A|\); the \(L\log_2|A|\) form is not valid for
   arbitrary full-support \(P\) (Remark 3.3a).*
4. *\(I_{\mathrm{sel}}(\Gamma;P)=0\) iff \(P(\Gamma)=1\) (in particular
   \(q=0\) gives \(I_{\mathrm{sel}}=\infty\)); if \(P(\Gamma)<1\), every
   a.s.-organizing policy has strictly positive expected KL cost. If \(q=0\),
   no policy with \(P_\sigma(\Gamma)=1\) exists (the minimum over the empty
   class is undefined/infinite); if \(q>0\) the minimum in item 2 exists.*

*Proof.* (1) For the a.s. case \(P_\sigma(\Gamma)=1\),
\[
D_{\mathrm{KL}}(P_\sigma\Vert P)
=\sum_{h\in\Gamma}P_\sigma(h)\log_2\frac{P_\sigma(h)}{P(h)}
\ge -\log_2\sum_{h\in\Gamma}P(h)=-\log_2 P(\Gamma),
\]
by Gibbs' inequality; equality iff \(P_\sigma(h)=P(h)/P(\Gamma)\) on
\(\Gamma\). For general \(p=P_\sigma(\Gamma)\), apply the log-sum inequality
separately to \(\Gamma\) and \(\Gamma^c\):
\[
\sum_{h\in\Gamma}P_\sigma(h)\log_2\frac{P_\sigma(h)}{P(h)}\ge p\log_2\frac p q,\qquad
\sum_{h\notin\Gamma}P_\sigma(h)\log_2\frac{P_\sigma(h)}{P(h)}\ge (1-p)\log_2\frac{1-p}{1-q},
\]
whose sum is \(d_2(p\Vert q)\). (2) follows by taking
\(P_\sigma=P(\cdot\mid\Gamma)\) (absolute continuity holds because \(P\) has
full support). (3) If \(\Gamma\) is reachable, a legal witness has positive
\(P\)-probability, so a deterministic policy selecting its next letter has
\(D_{\mathrm{KL}}=-\log_2 P(h)=\sum_{t=1}^{L}-\log_2 P(a_t\mid h_{<t})\le L\log_2(1/q_{\min}(P))<\infty\);
conversely finite KL requires support inside the support of \(P\). (4) is
immediate from (1)–(2). \(\square\)

**Remark 3.3a (forcing-cost bounds for arbitrary full-support baselines; correction of the \(L\log_2|A|\) bound).** Let \(P\) be any baseline law on histories that assigns strictly positive conditional probability to every enabled event at every reachable legal prefix, and write \(q:=P(\Gamma)\) for the goal probability (so item 1's \(p:=P_\sigma(\Gamma)\) is the policy success probability, not the baseline probability). Define the minimum positive one-step conditional probability
\[
q_{\min}(P):=\min\bigl\{P(e\mid h_{<t}):h_{<t}\text{ a reachable legal prefix},\ e\in\mathrm{En}(x(h_{<t}))\bigr\}>0,
\]
replacing \(\min\) by \(\inf\) if the reachable prefix set is infinite (assuming the infimum is positive). For the state-based baselines used in this note, \(q_{\min}(P)=\min_{x\text{ reachable},\,e\in\mathrm{En}(x)}P(e\mid x)\); for a one-step full-support law \(Q\) on \(A\), this is \(q_{\min}(Q)=\min_{a:Q(a)>0}Q(a)\). (An event with \(Q(a)=0\) is outside the support, so forcing it requires infinite KL.)

1. *Deterministic one-step forcing.* For \(\Gamma=\{a\}\) and \(P_\sigma=\delta_a\), \(P_\sigma(\Gamma)=1\) and
   \[
   C_{\mathrm{KL}}(\sigma;Q)=-\log_2 Q(a)\le\log_2\frac{1}{q_{\min}(Q)},
   \]
   with equality iff \(Q(a)=q_{\min}(Q)\). The exact cost is law-determined and can exceed \(\log_2|A|\) (the \(L\log_2|A|\) expression at \(L=1\)).
2. *Deterministic length-\(L\) witness.* If \(h=a_1\cdots a_L\) is a legal witness and \(\sigma_h\) is the deterministic policy selecting its letters (stopping at \(h\) under the declared history convention), then \(P_{\sigma_h}=\delta_h\) and
   \[
   C_{\mathrm{KL}}(\sigma_h;P)=-\log_2 P(h)
   =\sum_{t=1}^{L}-\log_2 P(a_t\mid h_{<t})
   \le L\log_2\frac{1}{q_{\min}(P)}.
   \]
   For a state-based baseline \(P(e\mid x)\), the summands are \(-\log_2 P(a_t\mid x_{t-1})\). The exact worst deterministic cost over all reachable legal histories of length at most \(L\) is \(-\log_2\min_{h\text{ legal},\,|h|\le L}P(h)\le L\log_2(1/q_{\min}(P))\), with equality whenever a legal length-\(L\) history takes a \(q_{\min}(P)\)-probability transition at every step (for a fixed goal event \(\Gamma\), the exact worst is \(-\log_2\min_{h\in\Gamma}P(h)\), item 3). For an i.i.d. full-support \(Q\) on length-\(L\) sequences, \(\min_{w\in A^L}Q^{\otimes L}(w)=q_{\min}(Q)^L\), so the worst sequence cost is exactly
   \[
   -\log_2\bigl(q_{\min}(Q)^L\bigr)=L\log_2\frac{1}{q_{\min}(Q)}.
   \]
3. *Randomized forcing policies.* In the unrestricted history-dependent policy class of Lemma 3.3, for every policy \(\sigma\) with \(P_\sigma(\Gamma)=1\) whose histories have length at most \(L\),
   \[
   D_{\mathrm{KL}}(P_\sigma\Vert P)
   =-H(P_\sigma)+\mathbb{E}_{P_\sigma}\bigl[-\log_2 P(h)\bigr]
   \le L\log_2\frac{1}{q_{\min}(P)},
   \]
   where \(H\) is base-2 entropy. The exact lower endpoint is
   \(I_{\mathrm{sel}}(\Gamma;P)=-\log_2 q\), attained by \(P(\cdot\mid\Gamma)\); the exact upper endpoint is
   \[
   \max_{h\in\Gamma}\bigl(-\log_2 P(h)\bigr)=-\log_2\min_{h\in\Gamma}P(h),
   \]
   attained by a deterministic point mass on a least-probable goal history. Randomization cannot exceed the deterministic maximum: \(P_\sigma\mapsto D_{\mathrm{KL}}(P_\sigma\Vert P)\) is convex, so the maximum over the simplex of distributions supported on \(\Gamma\) is at a vertex, while \(-H(P_\sigma)\le0\) lowers every nondegenerate mixture. If histories are not uniformly bounded in length, the \(L\) bounds do not apply and deterministic forcing cost can be unbounded.
4. *Uniform-baseline specialization and scope of \(L\log_2|A|\).* If \(P(e\mid h_{<t})\ge1/|A|\) for every reachable prefix and enabled event (in particular \(P_E\)), then \(q_{\min}(P)\ge1/|A|\) and
   \[
   -\log_2 P(h)\le L\log_2\frac{1}{q_{\min}(P)}\le L\log_2|A|.
   \]
   For \(P_E\), \(q_{\min}(P_E)=1/M\) with \(M:=\max_{x\text{ reachable},\,\mathrm{En}(x)\ne\varnothing}|\mathrm{En}(x)|\le|A|\), so the exact \(q_{\min}\)-form \(P_E\) bound is \(L\log_2 M\le L\log_2|A|\). Thus \(L\log_2|A|\) remains valid for \(P_E\) and for any baseline uniformly bounded below by \(1/|A|\), but it is not a bound for an arbitrary full-support baseline.
5. *Exact one-step counterexample.* Let \(A=\{a,b\}\) and \(Q(a)=\tfrac14\), \(Q(b)=\tfrac34\). Then \(q_{\min}(Q)=\tfrac14\) and \(\log_2(1/q_{\min})=2\) bits, while the old uniform bound would be \(L\log_2|A|=\log_2 2=1\) bit at \(L=1\). Forcing \(a\) (\(\Gamma=\{a\}\), \(P_\sigma(\Gamma)=1\)) gives
   \[
   C_{\mathrm{KL}}=-\log_2 Q(a)=2\text{ bits}>1\text{ bit},
   \]
   and \(I_{\mathrm{sel}}(\{a\};Q)=2\) bits as well; forcing \(b\) gives \(C_{\mathrm{KL}}=-\log_2 Q(b)=\log_2(4/3)\approx0.4150\) bits \(<1\). For \(\Gamma=A\), \(I_{\mathrm{sel}}=0\) is attained by the baseline \(Q\), while the deterministic policy \(\delta_a\) still pays \(2\) bits; over unrestricted policies with \(P_\sigma(A)=1\) the exact range is \([0,2]\) bits (minimum \(0\) at \(Q\), maximum \(2\) at \(\delta_a\); over deterministic policies it is \(\{\log_2(4/3),2\}\)). For \(L\) i.i.d. draws, the least-probable sequence \(a^L\) has probability \((1/4)^L\) and cost \(-\log_2((1/4)^L)=2L\) bits \(>L=L\log_2|A|\); a mixture \(\lambda\delta_{a^L}+(1-\lambda)\delta_{b^L}\) has
   \[
   D_{\mathrm{KL}}=L\bigl[2\lambda+(1-\lambda)\log_2(4/3)\bigr]-H_2(\lambda)\le2L,
   \]
   with equality only at \(\lambda=1\) (a nondegenerate randomization strictly lowers the cost).
6. *Separation from a.s. success and the \(p\)-versus-\(q\) distinction.* Lemma 3.3(1)'s binary-event bound
   \[
   D_{\mathrm{KL}}(P_\sigma\Vert P)\ge d_2(p\Vert q),\qquad p:=P_\sigma(\Gamma),\quad q:=P(\Gamma),
   \]
   holds for every full-support \(P\) and does not assume a uniform alphabet or the \(L\log_2|A|\) bound. Its a.s.-forcing case is \(p=1\), where \(d_2(1\Vert q)=-\log_2 q\): the lower bound is \(\log_2(1/q)\), using the baseline goal probability \(q\), never \(\log_2(1/p)\) with \(p=1\). For length-\(L\) histories with \(q<|A|^{-L}\), the minimum forcing cost \(I_{\mathrm{sel}}=\log_2(1/q)\) exceeds \(L\log_2|A|\) (at \(L=1\), \(q=1/4<1/2\) gives \(2>1\)). Conversely \(I_{\mathrm{sel}}=0\iff q=1\), so \(I_{\mathrm{sel}}>0\) iff the baseline does not organize almost surely (for \(q>0\)). What is *not* equivalent to baseline a.s. success is the existence of a finite-KL a.s.-organizing policy (reachability), nor does the forcing lower bound apply to a policy of success probability \(p<1\); the conditional KL minimum and the general bound \(d_2(p\Vert q)\) are therefore separated from the absorption equivalence (Theorem 7.1, Proposition 7.2; Remark 3.4, T4). The quantity \(d_2(p\Vert q)\) is a lower bound for a given policy success probability \(p\), not an upper bound on forcing cost; at \(p=q\) it is \(0\), attained by the baseline \(P\).

Thus the three scheduler-info notions do not coincide. Example W1 (T1 with
\(k=2\)): \(I_{\mathrm{sel}}(E)=\log_2 3\approx1.585\) bits; the goal-conditioned
policy attains \(C_{\mathrm{KL}}=\log_2 3\); the deterministic "choose \(a\)
then \(b\)" policy has \(C_{\mathrm{KL}}=\log_2 6\approx2.585\) bits; a
memoryless randomized policy "never choose the poison \(c\), choose uniformly
among the remaining enabled events" also attains \(\log_2 3\); and a table of
the 12 deterministic memoryless policies has 2 goal-achieving entries, so
indexing one of those costs \(\log_2 2=1\) bit in that restricted code (or
\(\log_2 6\approx2.585\) bits if one samples uniformly among all 12 and must
hit a goal-achieving one). Any claim about "bits of scheduler information"
must specify which of \(I_{\mathrm{sel}}\), \(C_{\mathrm{KL}}\), or code length
is meant, under which law and which policy class.

**Remark 3.4 (KL lower bound is conditional on \(P_\sigma(\Gamma)=1\); exact
\(p=1/2\), 1-bit non-a.s. counterexample).** Consider the finite event world
\(X=\{x_0,x_a,x_b,g_1,g_2,f_1,f_2\}\) with complete histories
\(ac,ad,be,bf\): \(a:x_0\to x_a\), \(b:x_0\to x_b\);
\(c:x_a\to g_1\), \(d:x_a\to g_2\); \(e:x_b\to f_1\), \(f:x_b\to f_2\);
\(G=\{g_1,g_2\}\) and \(\Gamma=\{ac,ad\}\) (endpoint in \(G\)). Under the
enabled-event baseline \(P_E\), \(P_E(ac)=P_E(ad)=P_E(be)=P_E(bf)=1/4\), so
\(q=P_E(\Gamma)=1/2\) and \(I_{\mathrm{sel}}(\Gamma;P_E)=1\) bit. Define
\(\sigma^*\): at \(x_0\) choose \(a,b\) with probabilities \(1/2,1/2\); at
\(x_a\) choose \(c\) with probability 1; at \(x_b\) choose \(e\) with
probability 1. Then \(P_{\sigma^*}(\Gamma)=1/2\) (not almost sure), while
\[
D_{\mathrm{KL}}(P_{\sigma^*}\Vert P_E)
=\tfrac12\log_2\frac{1/2}{1/4}+\tfrac12\log_2\frac{1/2}{1/4}=1\text{ bit}.
\]
Thus a policy with success probability \(1/2\) can pay \(I_{\mathrm{sel}}=1\)
bit and still fail a.s. success. Conversely, the baseline \(P_E\) itself has
success probability \(1/2\) and cost \(0\), so a universal claim "every policy
pays \(D_{\mathrm{KL}}\ge I_{\mathrm{sel}}\)" is false without the forcing
condition \(P_\sigma(\Gamma)=1\); the correct general lower bound is
\(d_2(p\Vert q)\) (here \(d_2(1/2\Vert1/2)=0\)). The conditional policy
\(P_E(\cdot\mid\Gamma)\) has success probability 1 and cost exactly 1 bit,
attaining the a.s. minimum; the deterministic policy selecting \(ac\) has
success probability 1 and cost \(2\) bits. Hence the existence/attainment of
the positive KL minimum \(I_{\mathrm{sel}}>0\) is not equivalent to baseline
almost-sure success.

## 4. Tiny exact counterexamples: linearization counts distort rarity

All numbers in §4 are exact rationals from exhaustive enumeration of the
stated finite worlds; no simulation. (See §9 for the validation commands.)

### 4.1 T1: \(k\) independent required events plus one poison

**World T1\((k)\).** Sites \(1,\dots,k+1\). State is \((S,\mathrm{status})\)
with \(S\subseteq\{1,\dots,k\}\) the set of required events fired and
status active/goal/fail. Initially \((\varnothing,\text{active})\). For
\(i\notin S\), \(a_i\) sets \(S\leftarrow S\cup\{i\}\); if \(S\) becomes
\(\{1,\dots,k\}\), status becomes goal (terminal). Event \(c\) (at site
\(k+1\)) sets fail (terminal) at any active state. Thus the
\(a_i\) are pairwise independent; \(c\) *conflicts* with every \(a_i\) (firing
\(c\) disables all remaining \(a_i\)), so in the operational independence
relation \(c\) is dependent with every \(a_i\).

Complete histories: the goal trace \(\tau_*=\{a_1,\dots,a_k\}\) (an antichain,
\(\lambda(\tau_*)=k!\)); for each proper \(S\) of size \(j<k\), a failure trace
\(S\cup\{c\}\) with \(\lambda=|S|!=j!\), because every \(a_i\in S\) precedes
\(c\). Hence there are \(2^k\) traces (all subsets of \(\{1,\dots,k\}\)),
\(\sum_{j=0}^{k-1}\binom{k}{j}j!=k!\sum_{i=1}^{k}1/i!\) failure words, and
\(k!\) goal words. Therefore
\[
P_T(\tau_*)=\frac1{2^k},\qquad
P_W(\tau_*)=\frac{1}{1+\sum_{i=1}^{k}1/i!}\ \xrightarrow[k\to\infty]{}\ \frac1e,
\qquad
P_E(\tau_*)=\prod_{j=1}^{k}\frac{j}{j+1}=\frac1{k+1}.
\]
Selection information \(-\log_2 P\) (bits):

| \(k\) | goal words | total words | traces | goal traces | \(P_W\) | \(P_T\) | \(P_E\) | \(I_W\) | \(I_T\) | \(I_E\) |
|---|---|---|---|---|---|---|---|---|---|---|
| 2 | 2 | 5 | 4 | 1 | 2/5 = .4000 | 1/4 = .2500 | 1/3 = .3333 | 1.3219 | 2.0000 | 1.5850 |
| 3 | 6 | 16 | 8 | 1 | 3/8 = .3750 | 1/8 = .1250 | 1/4 = .2500 | 1.4150 | 3.0000 | 2.0000 |
| 4 | 24 | 65 | 16 | 1 | 24/65 = .3692 | 1/16 = .0625 | 1/5 = .2000 | 1.4374 | 4.0000 | 2.3219 |
| 5 | 120 | 326 | 32 | 1 | 60/163 = .3681 | 1/32 = .0313 | 1/6 = .1667 | 1.4418 | 5.0000 | 2.5850 |
| 6 | 720 | 1957 | 64 | 1 | 720/1957 = .3679 | 1/64 = .0156 | 1/7 = .1429 | 1.4426 | 6.0000 | 2.8074 |

**Lesson.** Counting words makes the unique goal trace look *common*: its
word-uniform probability converges to \(1/e\approx0.368\), so word-based
selection information saturates at \(\log_2 e\approx1.443\) bits while the
number of causal histories doubles and both the trace-uniform and
enabled-event rarities diverge (\(k\) bits and \(\log_2(k+1)\) bits
respectively). This is an exact, unbounded distortion caused purely by
linearization multiplicity: the goal trace has \(k!\) linearizations, while
each failure trace has only \(j!\) for its \(j\) fired events. Note that the
enabled-event law is *not* trace-uniform here: \(P_E(\tau_*)=1/(k+1)\) lies
between the two extremes. Any statement such as "organization is rare under
uniform schedules" must specify whether "uniform" is over words, traces, or
enabled-event choices.

### 4.2 T2: enabled-event vs enabled-site law

Sites \(1,2\); one-step world from a single initial state, all events terminal.
Site 1 has \(m\) enabled events, one of which (\(a\)) is the goal; site 2 has
\(n\) enabled events, all failures. Under \(P_E\),
\(P_E(\text{goal})=1/(m+n)\). Under \(P_S^{\mathrm{en}}\) (uniform among the
two enabled sites, then uniform within the site),
\(P_S^{\mathrm{en}}(\text{goal})=\tfrac12\cdot\tfrac1m\).
For \(m=2,n=1\): \(1/3\) vs \(1/4\) (selection information \(1.5850\) vs
\(2\) bits). The ratio
\[
\frac{P_E(\text{goal})}{P_S^{\mathrm{en}}(\text{goal})}=\frac{2m}{m+n}
\]
varies over \((0,2)\); equivalently, the reciprocal
\(P_S^{\mathrm{en}}/P_E=(m+n)/(2m)\) is unbounded as \(n/m\to\infty\), so the
two "uniform" site/event laws disagree by an unbounded factor. If instead one
chooses uniformly among all sites including disabled ones
(\(P_S^{\mathrm{all}}\)), disabled sites contribute stutter steps and change
hitting-time distributions even when the eventual hit probability is 1: with
two sites and only site 1 enabled with one goal event, \(P_S^{\mathrm{en}}\) hits in 1 step
while \(P_S^{\mathrm{all}}\) hits with per-step probability \(1/2\) (mean 2
steps).

### 4.3 Path-6 calibration world: aggregate coincidences hide class weights

The Stage-1 calibration world is the generational path-6 world on the intact
initial state \((2\text{-raw})=(1,0,1,0,0,0)\) with events
nucleate/grow/role/catalyze (and disruption excluded for the schedule study),
goal = "scaffold \(\ge3\), role \(\ge2\), simple alternating
SCAFFOLD–ROLE–SCAFFOLD–ROLE chain length 4" (Stage-1 discovery note;
`generational_organization.py`, `scheduling_dependence_study`). Stage 1
reports 10/80 successful disruption-free length-5 words, and for length 6: 160
words, all terminal without disruption, 125 failing, 35 goal, 32 endpoints
\(\times\) 5 words. We recomputed the trace quotient for the same fixed-length
word sets using footprint independence (read–read overlap allowed; verified
diamond on all 94 reachable disruption-free states within 6 steps: 60
simultaneous independent pairs, 0 commutation failures; all 80 and 160 word
sets closed under adjacent swaps, 0 illegal swap targets, 0 endpoint
mismatches).

| length | words | goal words | trace classes | goal classes | endpoints | class sizes |
|---|---|---|---|---|---|---|
| 5 | 80 | 10 | 32 | 4 | 32 | \(16\times1,\ 16\times4\) |
| 6 | 160 | 35 | 32 | 7 | 32 | \(32\times5\) |

For length 5, the three aggregate goal probabilities coincide:
\(P_W=10/80=1/8\), \(P_T=4/32=1/8\), \(P_E=1/8\). But the per-class weights
do not coincide:

- trace-uniform: every one of the 32 classes has weight \(1/32\);
- word-uniform: a singleton class has weight \(1/80\), a size-4 class \(1/20\);
- enabled-event: every singleton class has weight \(1/256\); every size-4
  class has weight \(15/256\) (exact `Fraction` sum over its four words).

The goal set consists of two singleton classes and two size-4 classes. Hence
within the goal event, \(P_E\) puts \(15/16\) of the mass on the size-4
classes (and \(1/16\) on the singletons), word-uniform puts \(4/5\) on the
size-4 classes, and trace-uniform puts \(1/2\) on them. Thus the aggregate
"1/8" hides a factor-15 class weighting under \(P_E\) and a factor-4
linearization weighting under \(P_W\); \(P_E(\tau)\ne\lambda(\tau)\cdot
\text{const}\) here (Lemma 3.2's hypothesis fails). At length 6 all 32 trace
classes have size 5 and each class has enabled-event probability exactly
\(1/32\), so all three laws coincide on classes and all report 7/32. The
length-5/6 coincidence at the aggregate level is therefore accidental, not
structural. (In this calibration, trace classes and endpoints happen to be in
bijection at both fixed lengths; that is not a general fact.) Also note
\(P_E\) here is over disruption-free enabled events only, matching Stage-1's
enumeration; including `disrupt_*` events is a different law whose
disruption-free restriction is not \(P_E\). Stage-1's 10/80 and 160/160
terminal-without-disruption findings are untouched; this computation only
adds a quotient-level decomposition.

### 4.4 T6: distinct sites need not commute

State \((p,q)\in\{0,1\}^2\), initial \((0,1)\). Event \(a\) at site 1:
\(p:=q\) (reads site 2, writes site 1). Event \(b\) at site 2: \(q:=p\)
(reads site 1, writes site 2). Both are enabled in both orders, but
\[
(0,1)\xrightarrow{a}(1,1)\xrightarrow{b}(1,1),\qquad
(0,1)\xrightarrow{b}(0,0)\xrightarrow{a}(0,0).
\]
Distinct sites alone do not justify commutation. The footprint rule in §1.1
correctly marks \(a,b\) dependent (each reads the other's write), while a
naive "different sites commute" quotient would collapse two different causal
outcomes into one trace. This is the minimal unsound-independence warning for
level-4 claims: a causal-history count must be computed under an independence
relation verified by enabledness+commutativity (Clarke et al. 1999, §3).

## 5. Fair schedule classes and fairness failures

### 5.1 Definitions used

Let an infinite schedule be a sequence of sites or events; let a *run* be the
induced state sequence.

- **Site fairness (schedule-level, prior Lean form):** \(\sigma:\mathbb N\to S\)
  with every site occurring arbitrarily late: \(\forall s\in S\ \forall N\
  \exists n\ge N:\sigma(n)=s\). This is exactly
  `SiteFair` in `Stage6AlgebraicGeneral.lean` (prior stage 6), with
  `stage6_site_fairness_characterization`, `stage6_bounded_fair_implies_site_fair`,
  `stage6_round_robin_site_fair`, `stage6_single_site_not_site_fair`;
  bounded-window fairness implies site fairness, but round-robin is only one
  fair scheduler, not the definition of fairness.
- **Enabled-site fairness:** every site that is enabled infinitely often is
  selected infinitely often. Distinct from site fairness when disabled sites
  can be selected/stutter.
- **Unconditional fairness / impartiality:** every direction/event is chosen
  infinitely often along the run (Francez 1986, p. 46; attributed there to
  Lehmann–Pnueli–Stavi 1981: impartial).
- **Weak fairness / justice:** every direction continuously enabled from some
  point is eventually chosen (Francez 1986 p. 46; Dubois–Tixeuil Def. 3).
- **Strong fairness / compassion:** every direction enabled infinitely often
  is eventually chosen (Francez 1986 p. 46; Dubois–Tixeuil Def. 4).
- **Gouda (transition) strong fairness:** for every state-transition
  \((p,q)\) of the protocol, if \(p\) occurs infinitely often in the run, then
  \((p,q)\) occurs infinitely often (Gouda 2001, p. 120, §5 definition;
  Dubois–Tixeuil Def. 5). This is transition-level and strictly stronger than
  label/process strong fairness (Dubois–Tixeuil Proposition 2:
  \(\mathcal{GF}\subsetneq\mathcal{SF}\subsetneq\mathcal{WF}\subsetneq\mathcal{D}\);
  T8 below separates label-level from transition-level). In particular,
  event/site strong fairness does **not** force every transition from a
  recurring state (T8): the finite equivalence theorems below must use Gouda
  transition granularity (H4), not event/site SF.
- **Bounded fairness:** every event/site occurs in every window of \(B\) steps
  (prior Lean `BoundedFair`, stronger than site fairness); **bounded-delay
  fairness**, **extreme fairness**, and **equifairness** are reviewed in
  Francez (1986, §0.2, pp. 4–6).
- **Finite runs.** Francez (1986, p. 46) declares finite paths
  unconditionally, weakly and strongly fair. Gouda's (2001, §2 p. 115) model
  assumes at least one action is enabled at each state and defines computations
  as infinite. Which convention is used matters for terminal non-goal states;
  we state both.

Individual-run fairness is not a probability law: an i.i.d. full-support site
or event law is site-/event-fair almost surely (Borel–Cantelli), yet a
specific fair deterministic schedule (e.g. round-robin) can have probability
zero under that law. "Typical" and "every fair schedule" are different
requirements (§6).

### 5.2 Tiny exact fairness failures

**T3 (site fairness and weak fairness do not force organization; typical law
does).** Sites 1,2; states \((m,h)\), \(m\in\{0,1\}\), \(h\in\{0,1\}\); initial
\((0,0)\); goal \(h=1\). Events: \(a\) at site 1, enabled at \((0,0)\),
delivers \((1,0)\); \(b\) at site 1, enabled at \((1,0)\), delivers
\((0,1)\) (goal, terminal); \(r\) at site 2, enabled at \((0,0)\) and
\((1,0)\), delivers \((0,0)\) (resets mode). The site-fair schedule \(1,2,1,2,\dots\) produces
\[
(0,0)\xrightarrow{a}(1,0)\xrightarrow{r}(0,0)\xrightarrow{a}\cdots
\]
and never reaches the goal. Both sites occur infinitely often; \(a\) and
\(r\) occur infinitely often; \(b\) is enabled only transiently at \((1,0)\),
never continuously enabled. So the run is site-fair and weakly fair, but not
strongly fair (nor Gouda-fair: \((1,0)\) recurs, transition \(b\) never taken).
A site-fair schedule \(1,1,2,\dots\) fires \(a\) then \(b\) and reaches the
goal. Under the enabled-site law on the finite goal-capped state set
\(\{(0,0),(1,0),(0,1)\}\), the absorption equations
\(p_{00}=\tfrac12p_{10}+\tfrac12p_{00}\), \(p_{10}=\tfrac12+\tfrac12p_{00}\)
give \(p_{00}=1\): typical endogenous dynamics reaches the goal a.s. Thus
level 3 (typical) holds while level 4 (site-fair robust) fails; site fairness
is strictly weaker than event fairness, and an enabled-event/site run being
fair a.s. does not rule out a measure-zero fair failure.

**T5 (weak vs strong/Gouda fairness on a 2-cycle with a conditional exit).**
States \(x_0,x_1,G\); events \(r:x_0\leftrightarrow x_1\) (enabled at both
non-goal states), \(g:x_1\to G\) (enabled only at \(x_1\)). The run
\(r^\omega=(x_0,x_1,x_0,x_1,\dots)\) satisfies weak fairness: \(r\) fires
every step, and \(g\) is enabled infinitely often but never continuously
(disabled at \(x_0\)). It avoids \(G\). It violates strong fairness (event
\(g\) enabled infinitely often, never occurs) and Gouda fairness (state
\(x_1\) recurs, transition \(g\) never taken). With \(g\) assigned to site 1
and \(r\) to site 2, the site-fair stutter schedule site sequence
\(1,2,2,1,2,2,\dots\) also avoids the goal (site 1 is selected only at
\(x_0\), where \(g\) is disabled). Gouda's hypothesis holds here (finite,
\(G\) closed, every state has a path to \(G\)), and Gouda's Theorem 8 (2001,
pp. 120–121) implies every strongly fair (transition-level) computation
reaches \(G\). So T5 shows the exact weak/strong boundary while T3 shows that
site fairness cannot substitute.

**T4 (one-shot opportunities are missed even by Gouda-strong fairness).**
States \(0,1,2\) (\(0=x_0\), \(1=z\), \(2=G\)); events \(e^*\) at site 1,
enabled only at \(0\), sends \(0\to2\); \(f\) at site 2, enabled at \(0\) and
\(1\), sends \(0\to1\) and \(1\to1\). The run \(f^\omega\) stays at \(1\)
forever and avoids \(G\). State \(1\) recurs and its only transition \(f\)
recurs, so \(f^\omega\) is Gouda-strongly fair; event-strong fairness also
holds because \(e^*\) is enabled only once. Site fairness can be satisfied by
inserting site-1 selections at state \(1\) where \(e^*\) is disabled. Under
the enabled-event law, \(P_E(G)=\tfrac12\) (selection information exactly 1
bit); the deterministic policy "take \(e^*\) at \(0\)" pays \(1\) bit of KL.
Gouda's finite theorem does not apply because from state \(1\) no path to
\(G\) exists (weak stabilization fails). No recurrence-based fairness can
substitute for scheduler information when the only organizing opportunity is
transient.

**T8 (label-level strong fairness is weaker than Gouda transition-level
fairness).** States \(q,q',G\); event \(e\) is enabled at both \(q\) and
\(q'\), with \(q\xrightarrow{e}G\) and \(q'\xrightarrow{e}q'\); event \(r\)
toggles \(q\leftrightarrow q'\). The run
\(q\xrightarrow{r}q'\xrightarrow{e}q'\xrightarrow{r}q\xrightarrow{r}q'\cdots\)
recurs at \(q\) and \(q'\), fires the event label \(e\) infinitely often at
\(q'\), and never takes \(q\xrightarrow{e}G\). Label-level strong fairness
(every label enabled infinitely often occurs infinitely often) holds, yet the
goal is avoided; transition-level Gouda fairness fails because transition
\((q,G)\) is enabled at recurring \(q\) and never taken. Gouda's finite theorem
hypotheses hold (finite, \(G\) closed, weak stabilization), so Gouda fairness
(not label-level strong fairness) is the appropriate fairness granularity for
the finite equivalence. This is an exact counterexample to any claim that
event-label/site strong fairness forces every transition from a recurring
state: under label SF the recurring set \(\{q,q'\}\) need not be closed under
the enabled transition \((q,e,G)\).

**T7 (finite-trace linearizations traverse different intermediate causal
prefixes; linearization-level fairness is not trace-invariant).** Two bits
\((p,q)\), initial \((0,0)\); events \(a\) toggles \(p\) and \(b\) toggles
\(q\). They are independent and \(aabb\equiv abab\) (the trace with two \(a\)'s
and two \(b\)'s; both end at \((0,0)\)). The two linearizations visit different
intermediate states: \(aabb\) visits \((1,0),(0,0),(0,1)\), whereas \(abab\)
visits \((1,0),(1,1),(0,1)\). They also traverse different intermediate prefix
traces (\([aa]\) vs \([ab]\)). Thus a fairness predicate referring to
intermediate states, enablings or trace headings (e.g. "event \(e\) is enabled
at a recurring intermediate state", or Gouda recurrence of a transition from
\((1,1)\)) can hold for one linearization of a trace and fail for another. Fairness for causal histories must be defined on the
trace transition system/prefix lattice (or proven invariant under the
commutation congruence), not on arbitrary linearizations. If one instead uses
the every-linearization convention, it is a distinct stronger fairness
restriction and must not be identified with run-level Gouda fairness; no
transfer of Theorem 7.1 to an every-linearization trace convention is claimed.
(Repeated infinite words \(aabbaabb\cdots\) and \(abababab\cdots\) are distinct
infinite traces; the point here is the finite trace's different maximal
chains.)

## 6. Finite fair-trap and absorption facts

**Proposition 6.1 (finite fair-trap characterization; standard/rediscovery).**
*Let \(W\) be finite with no terminal states (every state has at least one
enabled event), let \(G\subseteq X\) be absorbing (closed under every enabled
transition), and consider Gouda transition-level strong fairness. The following
are equivalent:*

1. *every reachable bottom strongly connected component (bottom SCC) of the
   transition graph is contained in \(G\);*
2. *from every reachable state there is a finite path to \(G\) (weak
   stabilization);*
3. *every Gouda-strongly-fair computation from \(x_0\) eventually stays in
   \(G\) (visits \(G\)).*

*If instead there is a reachable bottom SCC \(D\subseteq X\setminus G\), then
there exists a Gouda-strongly-fair computation avoiding \(G\): enumerate all
transitions with source in \(D\) and concatenate paths inside \(D\) (which is
strongly connected and closed) to obtain a closed walk covering every
transition, and repeat it forever. If a non-goal terminal state is reachable
and finite maximal runs count as fair (Francez 1986 p. 46), that finite run is
also a fair failure. For finite Markov absorption under a full-support law,
(1) is equivalent to \(P(\text{reach }G)=1\).*

*Proof sketch.* (1)\(\Leftrightarrow\)(2): in a finite graph every infinite
path eventually stays in a bottom SCC, and every bottom SCC is reachable from
some state on the path; absorbing \(G\) prevents a bottom SCC from straddling
\(G\) and \(X\setminus G\). (2)\(\Rightarrow\)(3) is Gouda's Theorem 8 (2001,
pp. 120–121; finite + weakly stabilizing to closed \(P\) \(\Rightarrow\)
stabilizing under strong fairness). For (3)\(\Rightarrow\)(1), the closed-walk
construction in a bottom SCC \(D\subseteq X\setminus G\) is Gouda-strongly fair
and avoids \(G\). The Markov-chain statement is standard: with full support,
every finite path to a bottom SCC has positive probability, and a closed
non-goal SCC is entered with positive probability. \(\square\)

*Attribution and scope.* This is the finite fair-termination/SCC picture
(matching Gouda's Theorem 8; fair-termination theory in Francez 1986;
daemon taxonomy in Dubois–Tixeuil 2011) specialized to finite event worlds.
We claim no novelty for Proposition 6.1 itself.

## 7. Candidate theorem: zero scheduler information ⇔ absorption ⇔ Gouda-fair robustness

**Candidate Theorem 7.1 (finite absorption–information–fairness equivalence;
candidate synthesis, components standard).** Let \(W\) be a finite event world,
\(G\subseteq X\) absorbing, and assume:

- **(H1) finiteness:** \(X\) finite; no terminal states, or terminal states are
  handled by also requiring that no non-goal terminal state is reachable;
- **(H2) full-support baseline:** \(P=P_E\) (or any law assigning strictly
  positive probability to every enabled event at every reachable state);
- **(H3) finite-run convention:** finite maximal runs count as fair (Francez
  1986 p. 46) when quantifying "every fair maximal run";
- **(H4) fairness granularity:** fairness means Gouda transition-level strong
  fairness (Gouda 2001, p. 120), not site, weak, or label-level strong
  fairness.

Then the following are equivalent:

1. \(P_E(\text{reach }G)=1\) (endogenous organization is almost sure);
2. there is no reachable bottom SCC contained in \(X\setminus G\) (and no
   reachable non-goal terminal state);
3. every reachable state has a finite path to \(G\) (weak stabilization);
4. every maximal run that is fair under Gouda transition-level strong fairness
   (with finite maximal runs included per H3) reaches \(G\);
5. the selection information \(I_{\mathrm{sel}}(G;P_E)=0\), and the
   zero-information endogenous policy \(\sigma=P_E\) organizes a.s.

*Proof.* (1)\(\Leftrightarrow\)(2) is finite Markov absorption (positive
probability for every enabled transition). (2)\(\Leftrightarrow\)(3) is the
bottom-SCC argument of Proposition 6.1. (2)\(\Leftrightarrow\)(4) is
Proposition 6.1. (1)\(\Leftrightarrow\)(5) follows from Lemma 3.3(4).
\(\square\)

*Note on KL bounds.* The KL/selection lower bound of Lemma 3.3 is **not** a
condition equivalent to items 1–5, because it is conditional on the
forcing constraint \(P_\sigma(\Gamma)=1\) and holds even when the baseline
success probability is below 1. It is recorded separately as Proposition 7.2.

**Proposition 7.2 (conditional KL information bound; not an absorption
condition).** Let \(P\) be full support on a finite event world, \(\Gamma\) a
goal event with \(q=P(\Gamma)>0\) (under H1–H4, \(\Gamma=\text{reach }G\)).

- (a) Every policy with \(P_\sigma(\Gamma)=1\) satisfies
  \(D_{\mathrm{KL}}(P_\sigma\Vert P)\ge I_{\mathrm{sel}}(\Gamma;P)\), with
  equality iff \(P_\sigma=P(\,\cdot\mid\Gamma)\); the minimum over
  a.s.-organizing policies is attained and equals \(I_{\mathrm{sel}}(\Gamma;P)\).
- (b) For any policy with \(p=P_\sigma(\Gamma)\),
  \(D_{\mathrm{KL}}(P_\sigma\Vert P)\ge d_2(p\Vert q)\), which is \(0\) at
  \(p=q\) (attained by \(P\)) and is not the a.s. bound unless \(p=1\).
- (c) Consequently a positive minimum \(I_{\mathrm{sel}}>0\) or the existence of
  a finite-KL a.s.-organizing policy is not equivalent to (1). In T4,
  \(P_E(G)=1/2\) and \(I_{\mathrm{sel}}=1\) bit; in the exact four-history
  world of Remark 3.4, \(P_E(\Gamma)=1/2\), the non-a.s. policy \(\sigma^*\)
  has success \(1/2\) and cost \(1\) bit, the baseline \(P_E\) has success
  \(1/2\) and cost \(0\), and \(P_E(\cdot\mid\Gamma)\) has success \(1\) and
  attains the a.s. minimum \(1\) bit. If (1) fails but \(G\) is reachable, the
  a.s.-organizing policy is a different policy from \(P_E\); if \(G\) is
  unreachable \(q=0\) and no a.s.-organizing policy exists.

**Why the hypotheses are close to weakest.** Each dropped hypothesis admits an
exact finite/infinite counterexample:

- **Drop H1 (finiteness).** The infinite one-shot garden: states \(n\ge0\);
  at \(n\), event \(g_n\) is enabled once and goes to \(G\), and event \(f\)
  sends \(n\to n+1\). Under the local law choosing \(g_n\) with probability
  \(1/2\) (else \(f\)), \(P(\text{reach }G)=1\); yet \(f^\omega\) is
  Gouda-strongly fair (no state recurs, so no transition-recurrence obligation)
  and avoids \(G\). Here (1) holds and (4) fails. (This also shows the
  one-shot boundary persists in infinite state spaces.)
- **Drop the absorbing-\(G\) assumption (sustained organization).** Let
  \(x_0\to g\in G\) and \(g\to x_0\) be deterministic transitions. The baseline
  reaches \(G\) a.s. (so \(I_{\mathrm{sel}}(G)=0\) for "ever visit") but no run
  stays in \(G\); "eventually remains in \(G\)" fails. Sustained organization
  must replace absorbing \(G\) by a closed/repair-closed viability set or
  maintenance condition; finite absorption alone does not capture persistence
  through disturbance (program level 5).
- **Drop H2 (full support / law relativity).** In T4, take as "baseline" the
  deterministic policy choosing \(e^*\) at \(x_0\) (and \(f\) elsewhere): then
  \(P_{\text{baseline}}(G)=1\) and \(I_{\mathrm{sel}}=0\), yet the Gouda-fair
  failing run \(f^\omega\) still exists. A success probability is only
  meaningful relative to the declared law; a biased law can hide scheduler
  information inside its definition.
- **Drop H3 (finite-run convention).** If fairness constrains only infinite
  runs, add a reachable non-goal terminal state: every infinite fair run may
  reach \(G\), while a finite maximal run stops in failure. Gouda's model
  excludes such states by assuming at least one enabled action everywhere
  (Gouda 2001 p. 115).
- **Drop H4 (fairness granularity).** T3/T5 give site-fair/weakly-fair
  avoiding runs while (1)–(3) hold; T8 gives a label-strongly-fair avoiding run
  while (1)–(3) hold. These are the finite boundaries showing Gouda
  transition-level fairness is the right notion for equivalence (4).
- **Drop sound independence (causal quotient).** T6 shows the causal-history
  quotient itself can be unsound if independence is declared syntactically;
  all trace/index statements require Lemma 1.1's operational independence.

**Trace-quotient rider (candidate).** Under the local diamond for a global
independence relation \(I_W\) (Lemma 1.1), goal status is trace-invariant and
the bound of Lemma 3.1 applies to selection information: for any trace-invariant
goal event \(\Gamma\), \(|I_W(\Gamma)-I_T(\Gamma)|\le\log_2 M\), where \(M\) is
the maximum number of legal linearizations of a trace of the declared length.
If the enabled-set-size profile is also trace-invariant, \(P_E(\tau)\) is
given by Lemma 3.2. No such bound holds for \(P_E\) vs \(P_T\) when
linearizations have different enabled-size profiles (path-6 length 5 gives a
factor-15 class weight); there the causal-history quotient must be used to
state rarity at all.

### 7.1 What the theorem does and does not say about the seven levels

- **Levels 1–2 (planner/existential reachability):** under full-support \(P_E\),
  \(G\) is reachable iff a finite-information deterministic a.s.-organizing
  policy exists (Lemma 3.3(3)); the deterministic witness policy's KL cost is
  \(-\log_2 P_E(h)\le L\log_2 M\le L\log_2|A|\), where
  \(M=\max_{x\text{ reachable},\,\mathrm{En}(x)\ne\varnothing}|\mathrm{En}(x)|\)
  (Remark 3.3a). For an
  arbitrary full-support baseline \(P\), the corresponding bound is
  \(-\log_2 P(h)\le L\log_2(1/q_{\min}(P))\), which can be strictly larger
  than \(L\log_2|A|\). This constructs a forcing policy conditional on
  \(P_\sigma(G)=1\); it does not make baseline \(P_E\) a.s.
  (Proposition 7.2).
- **Level 3 (typical endogenous) vs level 4 (fair-schedule robust):** in
  finite absorbing worlds with full-support law and Gouda fairness they
  coincide (Theorem 7.1). Without finiteness they separate (infinite one-shot
  garden); with site/weak/label-strong fairness they separate even in finite
  worlds (T3, T5, T8); a site-/weak-fair failure can have probability zero
  under the typical law that reaches \(G\) a.s. (T3).
- **Level 4 vs level 5 (self-maintaining):** Theorem 7.1 assumes \(G\)
  absorbing; persistence through damage/repair requires a closed or
  repair-stable viability set and remains open. The theorem is a reachability
  baseline, not a definition of sustained organization.
- **Levels 6–7 (self-enabling, unbounded cumulative development):** not
  addressed by fixed finite reachability; require growing state/goal families
  and an information-rate formulation (§10).

## 8. Neighboring literature and prior-art ledger

Tags: **[read]** = primary text passages read via `fetch_content`;
**[abs/bib]** = abstract/bibliographic record read, full text not read;
**[via]** = definition read in a secondary primary source that attributes it.

1. **[read]** A. Mazurkiewicz, "Introduction to Trace Theory", in V. Diekert
   and G. Rozenberg (eds.), *The Book of Traces*, World Scientific, 1995,
   Ch. 1, DOI 10.1142/9789814261456_0001 (book DOI 10.1142/2563).
   Read §1.3 eq. (1.4), §1.4 Theorem 1.4.8, §1.6 eq. (1.38), Propositions
   1.6.3–1.6.4, Theorem 1.6.5. PDF:
   https://www.mimuw.edu.pl/~sl/teaching/23_24/TW/LITERATURA/book-of-traces-intro.pdf
2. **[read]** E. M. Clarke, O. Grumberg, M. Minea, D. Peled, "State space
   reduction using partial order techniques", *Int. J. Softw. Tools Technol.
   Transfer* 2 (1999) 279–287. Read §3, p. 281 (independence = enabledness +
   commutativity; \(n!\) orderings vs \(n+1\) states).
   https://www.cs.cmu.edu/~emc/papers/Papers%20In%20Refereed%20Journals/Space%20Reduction%20Using%20Partial%20Order%20Techniques.pdf
3. **[abs/bib]** D. Peled, "All from one, one for all: on model checking
   using representatives", CAV 1993, LNCS 697, DOI
   10.1007/3-540-56922-7_34 (abstract).
4. **[abs/bib]** G. Brightwell, P. Winkler, "Counting linear extensions is
   #P-complete", *Proc. 23rd ACM STOC* (1991) 175–181, DOI
   10.1145/103418.103441; survey version "Counting linear extensions",
   *Order* 8(3) (1992) 225–242, DOI 10.1007/BF00383444. Abstract states the
   #P-completeness result; scanned PDF/abstract page read, full proof not
   re-read.
5. **[read]** B. Bond, L. Levine, "Abelian networks I. Foundations and
   examples", *SIAM J. Discrete Math.* 30(2) (2016) 856–874, DOI
   10.1137/15M1030984; arXiv:1309.3445v3. Read Definitions 2.1–2.2,
   Lemmas 4.1–4.4, Theorem 4.6, Lemma 4.7.
6. **[read]** S. Abbes, "Introduction to Probabilistic Concurrent Systems",
   *Fundamenta Informaticae* 187(2–4) (2022), DOI 10.3233/FI-222133;
   arXiv:2111.00507v6. Read introduction and §2.1 excerpts (interleavings
   indistinguishable, uniform measure equal weight to infinite traces, random
   one-letter walk lacks composition). **[abs/bib]** S. Abbes, J. Mairesse,
   "Uniform and Bernoulli measures on the boundary of trace monoids",
   *J. Combin. Theory Ser. A* 135 (2015) 201–236, DOI
   10.1016/j.jcta.2015.05.003; arXiv:1407.5879 (abstract).
7. **[read]** N. Francez, *Fairness*, Springer, 1986, DOI
   10.1007/978-1-4612-4886-6. Read §0.2 pp. 4–6 (taxonomy) and Ch. 2 p. 46
   (unconditional/weak/strong fairness; finite paths fair; attribution to
   Lehmann–Pnueli–Stavi: impartial/just/fair).
8. **[via]** D. Lehmann, A. Pnueli, J. Stavi, "Impartiality, justice and
   fairness: The ethics of concurrent termination", ICALP 1981, LNCS 115,
   pp. 264–277, DOI 10.1007/3-540-10843-2_22. **[abs/bib]** Bibliographic
   record verified; definitions read via Francez (1986, p. 46), not from the
   paywalled full text.
9. **[read]** M. G. Gouda, "The Theory of Weak Stabilization", WSS 2001,
   LNCS 2194, pp. 114–123. Read §2 (definitions; weak stabilization p. 116),
   §5 (strong fairness definition and Theorem 8, pp. 120–121).
   https://www.cs.utexas.edu/~gouda/papers/conference/The%20Theory%20of%20Weak%20Stabilization.pdf
10. **[read]** S. Dubois, S. Tixeuil, "A Taxonomy of Daemons in
    Self-Stabilization", arXiv:1110.0334v1 (2011). Read §2–§3 (Definitions
    1, 3, 4, 5; Proposition 2: \(\mathcal{GF}\subsetneq\mathcal{SF}
    \subsetneq\mathcal{WF}\subsetneq\mathcal D\)).
    **[read]** D. Angluin, J. Aspnes, D. Eisenstat, E. Ruppert,
    "The Computational Power of Population Protocols", *Distributed Computing*
    20(4) (2007) 279–304; arXiv:cs/0608084. Read §4 fair-execution definition
    and §2.1 probabilistic population protocols (uniform random pair replaces
    fairness).
11. **[read]** N. Lynch, R. Segala, F. Vaandrager, "Compositionality for
    Probabilistic Automata", CONCUR 2003, LNCS 2761, pp. 208–221, DOI
    10.1007/978-3-540-45187-7_14. Read pp. 211–213: scheduler
    \(\sigma:\mathrm{frags}^*(P)\to\mathrm{SubDisc}(D)\), deterministic
    scheduler, trace distribution, non-compositionality of trace-distribution
    preorder.
12. **[read]** N. Fatès, "A Guided Tour of Asynchronous Cellular Automata",
    *J. Cellular Automata* 9(5–6) (2014) 387–416. Read §2.1 fully asynchronous
    (uniform over all cells), \(\alpha\)-asynchronous, random/fixed sweeps,
    non-deterministic vs stochastic updating.
    **[abs/bib]** B. Schönfisch, A. M. de Roos, "Synchronous and asynchronous
    updating in cellular automata", *BioSystems* 51(3) (1999) 123–143, DOI
    10.1016/S0303-2647(99)00025-8 (bibliographic record and Fatès's citation).
13. **[read]** E. Todorov, "Efficient computation of optimal actions", *PNAS*
    106(28) (2009) 11478–11483, DOI 10.1073/pnas.0710743106. Read eq. (2) KL
    control cost \(q(x)+\mathrm{KL}(u\|\ p)\) and eq. (6) optimal action.
14. **[read]** H. Touchette, S. Lloyd, "Information-Theoretic Limits of
    Control", *Phys. Rev. Lett.* 84(6) (2000) 1156–1159, DOI
    10.1103/PhysRevLett.84.1156; arXiv:chao-dyn/9905039. Read Theorem 2,
    eq. (3): \(\Delta H_{\rm closed}\le\Delta H_{\rm open}+I(X;C)\).
15. **[abs/bib]** M. Nielsen, G. Plotkin, G. Winskel, "Petri nets, event
    structures and domains, part I", *Theoret. Comput. Sci.* 13(1) (1981)
    85–108, DOI 10.1016/0304-3975(81)90112-2 (bibliographic; event structures
    for conflicts).
    **[abs/bib]** D. T. Gillespie, "Exact stochastic simulation of coupled
    chemical reactions", *J. Phys. Chem.* 81(25) (1977) 2340–2361, DOI
    10.1021/j100540a008 (bibliographic; embedded exponential race).
16. **Internal prior work.** Stage-1 discovery note
    `.pi/dialectic/runs/d-20261231T092855-86b69918/discoveries/stage-1.md`
    (path-6 10/80 length-5, 160 length-6 terminal, 125 fail, 35 goal, 32
    endpoints \(\times5\), 7 goal endpoints); `experiments/autonomous_organization/dialectic/stage1/generational_organization.py`
    (`scheduling_dependence_study`); prior stage-6 Lean definitions/theorems
    `SiteFair`, `BoundedFair`, `stage6_bounded_fair_implies_site_fair`,
    `stage6_site_fairness_characterization`, `stage6_round_robin_site_fair`,
    `stage6_single_site_not_site_fair` in
    `experiments/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/Stage6AlgebraicGeneral.lean`.

**Prior-art status.** Targeted searches (trace theory/probabilistic true
concurrency, fairness taxonomy, Gouda fairness, self-stabilization daemon
taxonomy, population protocols, partial-order reduction, linear-extension
counting, KL control) found no single source stating the exact package
"zero scheduler information \(\Leftrightarrow\) a.s. endogenous absorption
\(\Leftrightarrow\) Gouda-fair robustness" with the trace-quotient and
word-count distortion counterexamples. This is *not* a novelty claim: every
component (trace quotient, SCC/fair termination, Gouda Theorem 8, KL/Gibbs
bound, #P-completeness, site vs event update laws) is established, and the
finite theorem may be a repackaging of known fair-termination results.

## 9. Validation record for this note

All computations are ephemeral exact `Fraction`/integer enumerations run from
this session; no file other than this note was created or modified.

- **T1 family:** enumerated complete legal words for \(k=2,\dots,6\) (and
  \(k=7\) for the limit check); trace classes via swaps of independent
  \(a_i\); exact fractions confirm the table and formula
  \(P_E=1/(k+1)\); class-size histograms match the \(j!\binom{k}{j}\)
  failure traces (e.g. \(k=3\): sizes \(1\times4, 2\times3, 6\times1\)). Check:
  5, 16, 65, 326, 1957 words.
- **T2:** exact arithmetic \(P_E=1/(m+n)\), \(P_S^{\mathrm{en}}=1/(2m)\); ratios
  for \((m,n)=(2,1),(2,5),(3,10)\).
- **T3–T6, T8:** explicit transition tables; verified alternating schedule
  avoids goal while both sites fire; solved finite absorption equations
  (\(p_{00}=1\)); verified \(f^\omega\) and \(r^\omega\) state sequences;
  verified T6 endpoints \((1,1)\) vs \((0,0)\); verified T8 recurring
  \(q,q'\) with event label \(e\) occurring only at \(q'\).
- **T7:** printed state sequences for \(aabb\) and \(abab\): \((1,1)\) occurs
  only in \(abab\); endpoints both \((0,0)\); same finite trace (two \(a\)'s,
  two \(b\)'s in a free commutative monoid).
- **Remark 3.4 KL counterexample:** verified exact four-history world
  \(P_E(ac)=P_E(ad)=P_E(be)=P_E(bf)=1/4\), \(\Gamma=\{ac,ad\}\),
  \(q=1/2\), \(I_{\mathrm{sel}}=1\) bit; \(\sigma^*\) probabilities
  \((1/2,1/2)\) at \(x_0\), deterministic \(c\) at \(x_a\), deterministic
  \(e\) at \(x_b\), giving \(P_{\sigma^*}(\Gamma)=1/2\) and
  \(D_{\mathrm{KL}}=(1/2)\log_2 2+(1/2)\log_2 2=1\); baseline cost 0,
  conditional \(P_E(\cdot\mid\Gamma)\) success 1 and minimum cost 1 bit,
  deterministic \(ac\) success 1 and cost 2 bits.
- **Arbitrary-baseline forcing bounds (eighth-auditor correction):** for
  \(A=\{a,b\}\), \(Q(a)=1/4\), \(Q(b)=3/4\), exact rational checks give
  \(q_{\min}=1/4\), \(-\log_2 Q(a)=2>\log_2 2=1\), and
  \(-\log_2 Q(b)=\log_2(4/3)<1\) (exact inequality \(3/4>1/2\)); for
  \(L\) i.i.d. draws \(Q(a^L)=4^{-L}\) gives \(-\log_2 Q(a^L)=2L>L\);
  the two-sequence mixture identity
  \(D_{\mathrm{KL}}=L[2\lambda+(1-\lambda)\log_2(4/3)]-H_2(\lambda)\)
  was checked numerically against the direct sum for \(L=1,2,3,10\) and
  \(\lambda\in\{0,1/4,1/2,1\}\) (always \(\le2L\)); and the \(P_E\)
  specialization \(q_{\min}(P_E)=1/M\ge1/|A|\) gives
  \(L\log_2 M\le L\log_2|A|\). No experiment/code/data file was modified
  by this correction.
- **Path-6:** imported `generational_organization.py`/`autonomy_core.py`
  read-only; enumerated disruption-free words L=5 (80 words, 10 goal) and
  L=6 (160 words, 35 goal, 32 endpoints), reproducing Stage-1 totals. Defined
  footprint independence (distinct write sites; neither write in the other's
  reads), checked local diamond on all 94 disruption-free states reachable
  within 6 events (60 simultaneously enabled independent pairs, 0 failures),
  and computed trace classes by swap-union: L=5 32 classes (16 size 1, 16 size
  4; 4 goal classes), L=6 32 classes (all size 5; 7 goal classes); closed
  under swaps (0 illegal targets, 0 endpoint mismatches); exact `Fraction`
  per-class enabled-event weights: L=5 singletons \(1/256\), size-4
  \(15/256\); L=6 all \(1/32\).
- No staged files. The original validation above was confined to this note;
  the eighth-auditor correction additionally edits `theorem_map.tsv` rows
  TM-18/TM-19, and no other file was edited by this correction.

## 10. Open questions and residual risks

1. **Sustained organization beyond absorption.** Theorem 7.1 concerns finite
   absorption/reachability. A repair-closed viability set, damage/decay
   transitions and maintenance fairness (level 5) need a separate closure
   theory; the absorbing hypothesis is not a definition of persistence.
2. **Infinite/growing worlds and information rates.** The one-shot garden
   shows \(P_E(G)=1\) does not imply Gouda-fair robustness without finiteness.
   For growing systems define an information rate such as
   \(\liminf_L -\tfrac1L\log_2 P_L(G)\), compare enabled-event, site and
   race laws, and settle whether trace-uniform rarity can be attained by local
   (non-global) schedulers.
3. **Enabled-event vs enabled-site vs all-site laws.** T2 and the stutter
example in §4.2 separate them with exact finite numbers. Which law is the physically justified endogenous one
   in a clock-free event world is a modeling choice requiring its own argument
   (rates from local commitment, site capacity, etc.); an unfounded choice can
   shift organization probabilities without bound.
4. **Trace-level scheduler policies and memory.** Characterize minimal
   causal-history memory/state needed to implement goal-conditioned policies
   on the trace automaton; relate policy description length and KL cost within
   a declared finite policy class (the W1 illustration shows they differ).
5. **Fairness on the quotient.** T7 shows linearization-level fairness is not
   trace-invariant; a trace-level definition (fair maximal chains in the
   prefix lattice, or fairness of enabled event classes) still needs a full
   theory and comparison with Gouda/SF/WF on the trace automaton.
6. **Non-abelian / conflict semantics.** T6 and non-commuting event rules
   require event structures or state-indexed concurrent systems; the trace
   monoid quotient only applies under Lemma 1.1's operational diamond.
7. **Literature evidence qualifications.** Lehmann–Pnueli–Stavi definitions
   were read via Francez (1986, p. 46), not the paywalled ICALP text;
   Brightwell–Winkler was read at abstract/bibliography level only; Schönfisch–
   de Roos via bibliographic/Fatès; Nielsen–Plotkin–Winskel and Gillespie are
   bibliographic context. No direct prior-art match for the packaged theorem
   was found, but no novelty claim is made.
8. **Path-6 coincidence.** Trace classes equalling endpoints at fixed lengths
   5 and 6 is specific to this calibration; it must not be generalized, and
   the disruption-free restriction must be kept explicit when quoting the
   10/80 and 160/160 numbers.
