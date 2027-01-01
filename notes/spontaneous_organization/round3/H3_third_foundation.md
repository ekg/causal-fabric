# H3 — Reservoir–Closure Rewriting (RCR): trap, siphon and invariant structure for self-maintaining causal organization

*Round 3 Program H, third independent speculative foundation. Working note,
2027-01-01.*

*Mandatory orientation read in full before this note: `AGENTS.md`,
`DIRECTION.md`, `AUTONOMOUS_ORGANIZATION_AGENDA.md`,
`manuscript_necessary_fabric.md`,
`notes/spontaneous_organization/round2/orientation.md`,
`notes/spontaneous_organization/round2/OPERATOR_DIRECTIVE.md`,
`notes/spontaneous_organization/round3/orientation.md`. Governing vision:
`DIRECTION.md`. Additive note only; no prior file edited. Exact artifacts are
under `experiments/spontaneous_organization/round3/h_foundations/` with
RCR-specific names (`rcr_core.py`, `run_rcr.py`, `verify_rcr.py`,
`data/rcr_exact_results.json`, `tests/test_rcr.py`, `H3_RCR_README.md`); they are
separate from the Round-2 `h_foundations/` directory containing H1/OCS and
H2/CSM. No physical, quantum, gravitational, agency, selection or empirical
claim is made. No priority or novelty claim is made; see §8.*

## 0. Orientation record

1. **Conceptual question (`DIRECTION.md`; Round-3 orientation).** Under what
   conditions can an organization maintain and develop the causal fabric
   necessary for its own continued existence? This note isolates the structural
   half of the question: when is a set of operational distinctions
   *non-extinguishable by any legal history*, when is it *irreversibly
   extinguished*, when does it support *active self-production*, and what does
   adding an interaction do to those properties? The resulting formulation is
   called Reservoir–Closure Rewriting (RCR).
2. **Alternative explanations, competing formulations, assumptions.** Alternative
   foundations include Round-2 H1 Operational Context Sheaves (supplied
   compatibility cover, behavior presheaf, global sections, cohomological
   obstruction), Round-2 H2 Current-Supported Maintenance (rate law, stationary
   current, cycle affinity and entropy production, committor), Round-1
   Distinction-Event Worlds/SROS, chemical organization theory (COT), RAF/CAF
   autocatalytic-set theory, and self-stabilization. RCR's primitives are a
   finite set of distinction places, a finite set of elementary multiset-
   rewriting events, and an initial marking. Explicit assumptions: this is a
   finite well-mixed rewriting specialization (ordinary or weighted
   place/transition Petri net); no global clock, spatial lattice, metric,
   dimension, or supplied graph topology is primitive; event order is the only
   temporal order; traps, siphons and P-invariants are relative to the declared
   rule set and to a declared support subset \(Q\); reachability is exact only
   for the finite worlds enumerated; fairness quantifiers and any stochastic
   kernel are declared, not presumed; a whole-net trap can be trivial, so
   minimal/proper traps and other certificates are reported separately.
3. **Advance, boundary result, failure.** An advance would be a precise
   separation of scheduler-independent structural persistence (traps),
   irreversible extinction classes (empty siphons), quantitative reservoir
   conservation (P-invariants), active self-production, and reachability, plus
   an exact admissibility condition on added interactions and exact minimal
   models/counterexamples. Boundary results (trap sufficiency but not
   necessity at fixed markings; product closure and trap independence; a
   marked trap+siphon that supports no P-invariant; state-equation sufficiency
   failure; fairness-relative recurrence/generativity; non-nested minimal traps)
   count as progress. Failure would be equating a marked trap with active
   organization, rewarding static or endlessly noisy behavior, treating the
   whole place set as informative, importing a supplied geometry or clock, or
   using theorem/probe counts as progress.
4. **Avoiding count/checklist progress.** No single scalar "organization" value
   is defined. The RCR verdict is a profile vector: traps, minimal/marked
   traps, siphons, initial/reachable empty siphons, P-invariant supports and
   weights, product-closure flags, terminal SCC/recurrent event sets, fairness
   and generative profiles. Enumeration counts below
   (18 worlds, 24 minimal-class worlds, 609 verifier checks) are validation
   scaffolding, not progress measures. The conceptual content is the
   definitions and the exact separations.
5. **Unresolved and possible redirection.** Open: probabilistic/continuous
   versions and asymptotic survival scaling; local/site versions and comparison
   of geometric versus low-diameter fabrics; functional differentiation;
   infinite-state nets; Lean formalization; full-text prior-art debt. If
   cross-foundation testing shows that the trap/siphon criterion is too weak to
   separate functional organization from minimal turnover, the next objective
   should enrich RCR with interaction interfaces and functional roles, not
   enumerate more fixed nets.

## 1. Formulation: Reservoir–Closure Rewriting

The motivating observation is that "self-maintenance" mixes at least three
different questions: (i) can a distinction or support be emptied by some legal
history? (ii) is a quantitative resource conserved or drained? (iii) are the
events that touch a support actually recurring and producing every member?
Finite multiset rewriting with standard Petri-net structure separates these
questions sharply because traps, siphons and P-invariants have exact
combinatorial/algebraic characterizations while the firing order remains
explicit. The Petri-net notions are classical (Murata 1989; Heiner, Gilbert &
Donaldson 2008; Esparza 2019; Rakow 2011); RCR's contribution is their assembly
into an operational foundation and the exact counterexample package below, not
the invention of the notions.

### 1.1 Definitions

**Definition 1 (Rewriting world).** A finite *rewriting world* is a tuple
\[
 W=(P,E,I,O,m_0)
\]
where \(P\) is a finite nonempty set of **distinction places**, \(E\) is a finite
set of **elementary events**, \(I_e,O_e:P\to\mathbb N\) are finite input/output
multiplicities (a multiset per event), and \(m_0\in\mathbb N^P\) is the initial
marking. Its incidence matrix is
\[
 C(p,e)=O_e(p)-I_e(p).
\]
No spatial sites, edges, metric, coordinates or global clock are primitive.
An event occurrence is a transformation; composability is firing order.

**Definition 2 (Legal history; endpoint and state equation).** Event \(e\) is
enabled at marking \(m\), written \(m[e\rangle\), iff \(I_e(p)\le m(p)\) for all
\(p\in P\). If enabled, firing yields
\[
 m' = m - I_e + O_e \quad (m[e\rangle m').
\]
A finite *history* is a legal word \(e_1\ldots e_n\) from \(m_0\); its firing
count (Parikh) vector \(x_e\) counts occurrences of \(e\). Induction on \(n\)
gives the **state equation**
\[
 m_n = m_0 + Cx. \tag{1}
\]
Equation (1) is necessary but not sufficient for reachability: it records net
token change, not whether some legal ordering exists. This is standard
(Esparza 2019, Lemma 4.2.4, Prop. 4.2.8, Remark 4.2.10: the converses of the
semi-decision propositions fail; also Heiner et al. 2008, Def. 8 and §4.2).
The exact witness `W_state_gap` is discussed in §3 and §4.

**Definition 3 (Trap, siphon, marked support).** Let \(Q\subseteq P\) be
nonempty.
- \(Q\) is a **trap** iff for every \(e\in E\),
  \[
  I_e\cap Q\neq\emptyset \implies O_e\cap Q\neq\emptyset
  \]
  (every event consuming from \(Q\) returns at least one token to \(Q\);
  equivalently \(Q^\bullet\subseteq{}^\bullet Q\) in the notation of Heiner
  et al. 2008, Def. 9 and Esparza 2019, Def. 4.4.7).
- \(Q\) is a **siphon** (structural deadlock/co-trap) iff for every \(e\in E\),
  \[
  O_e\cap Q\neq\emptyset \implies I_e\cap Q\neq\emptyset
  \]
  (every event producing into \(Q\) must consume from \(Q\); equivalently
  \({}^\bullet Q\subseteq Q^\bullet\), Esparza 2019, Def. 4.4.1; Heiner et al.
  2008, Def. 9).
- A support \(Q\) is **marked** at \(m\) iff \(m(Q)=\sum_{q\in Q}m(q)>0\), and
  **empty** at \(m\) iff \(m(Q)=0\).

**Definition 4 (P-invariant / reservoir).** A nonzero nonnegative vector
\(y\in\mathbb N^P\setminus\{0\}\) with \(y^T C=0\) is a **P-invariant** (also
called an S-invariant in Esparza 2019, Def. 4.3.1; a place invariant in
Heiner et al. 2008, Def. 8). Its **support** is \(Q_y=\{p:y_p>0\}\). The
*reservoir weight* \(y^T m\) is invariant under every legal firing (by
induction from (1)).

**Definition 5 (Product closure, for COT comparison only).** \(Q\) is
**product-closed** iff for every event \(e\) with
\(\operatorname{supp}(I_e)\subseteq Q\), also
\(\operatorname{supp}(O_e)\subseteq Q\). This is the set-level closure
condition of chemical organization theory (Dittrich & Speroni di Fenizio 2007,
Def. 3: all reactions whose reactant multiset lies in \(Q\) have products in
\(Q\)). It is not a primitive RCR maintenance predicate; §4 compares it with
trap persistence.

**Definition 6 (Reachable graph, SCCs, recurrent events).** The reachable
marking graph \(G(W)\) has vertices the markings reachable from \(m_0\), and
labelled edges \(m\xrightarrow{e}m'\) for every enabled firing. In a finite
terminal strongly connected component (SCC) \(K\), let \(E_K\) be the events
labelled on edges with both endpoints in \(K\). In a finite graph every
infinite history eventually stays in a terminal SCC; the standard Petri-net
criterion (Heiner et al. 2008, Def. 11 and p. 240) is that a net is live iff
every transition belongs to all terminal SCCs. This is an event-order analysis,
not a clock-time analysis.

**Definition 7 (Declared fairness classes).** For an infinite legal history
\(h=(m_0,e_1,m_1,\ldots)\) and event \(t\) (following Rakow 2011, Def. 2.5.1,
pp. 19–20, for singleton fairness constraints):
- \(h\) is **weakly fair w.r.t. \(t\)** iff if \(t\) is continuously enabled
  from some point onward, then \(t\) fires infinitely often;
- \(h\) is **strongly fair w.r.t. \(t\)** iff if \(t\) is enabled infinitely
  often, then \(t\) fires infinitely often.
Strong fairness implies weak fairness but not conversely (Rakow 2011,
Prop. 2.5.2, p. 21). We report fairness w.r.t. the declared event set, or for
all singletons. A **positive stochastic kernel** is an explicitly declared
distribution giving positive probability to every enabled event at every
marking; it is a modeling choice, not a justified distribution over worlds, and
no cross-world typicality is claimed. Where a kernel is used below, only
almost-sure statements in a specified finite Markov chain are meant.

**Definition 8 (RCR sustaining witness and organization profile).** For an
infinite legal history \(h\), define
\[
 E_\infty(h)=\{e: e_t=e\text{ infinitely often}\},\qquad
 P_\infty(h)=\{p:\text{some }e\in E_\infty(h)\text{ has }O_e(p)>0\}.
\]
A pair \((Q,h)\) is an **RCR sustaining witness** iff:
1. \(Q\) is a nonempty trap marked at \(m_0\);
2. \(E_\infty(h)\neq\emptyset\) and \(Q\subseteq P_\infty(h)\) (every place in
   \(Q\) is produced infinitely often by recurrently fired events);
3. the marking changes infinitely often along \(h\) (nondegenerate turnover; a
   constant marking, including null self-loops, does not count).
The witness is qualified by the scheduler class \(\Sigma\in\{\text{legal
infinite},\text{weakly fair},\text{strongly fair},\text{positive-kernel
a.s.}\}\). The **RCR organization profile of \(W\)** is the vector of:
all traps; minimal traps; marked traps and marked minimal traps; siphons;
initial and reachable empty siphons; P-invariant supports and weights;
product-closure flags; terminal SCCs and their internal events; the sustaining
witnesses per scheduler class; and the generative profile below. No scalar is
formed, and none of the components is claimed to capture biological function,
agency or evolutionary selection.

**Definition 9 (Generative profile).** A minimal trap \(Q'\) that is unmarked
at \(m_0\) gives a **generative step from \(Q\)** if some legal history from
\(m_0\) reaches a marking marking both \(Q\) and \(Q'\), while ablating the
initial tokens on \(Q\) (setting \(m_0(q)=0\) for \(q\in Q\), keeping the same
rules and all other initial tokens) makes every marking with \(Q'\) marked
unreachable. We separately report whether the step is merely reachable, forced
under weak fairness, forced under strong fairness, or almost sure under a
declared positive kernel. This is an operational enablement/dependence
relation, not a definition of function or selection.

### 1.2 A structural boundary on minimal traps

If \(Q_1\subsetneq Q_2\) and \(Q_1\) is a trap, then \(Q_2\) is a trap (adding
places cannot create a new consumer-without-return for an existing trap), so
\(Q_2\) is not minimal. Therefore **minimal traps form an antichain**: a
single minimal persistence core cannot grow by strict nesting. "Cumulative
organization" in RCR must be accumulation of incomparable/overlapping minimal
cores or reservoir modes, not nested enlargement of one minimal trap. The
exact generative witness `W_generate` builds a second minimal trap
`Q'={c,d}` incomparable to `Q={a,b}`.

## 2. Propositions and boundary results

**Proposition 1 (Fundamental trap/siphon/invariant properties; standard).**
Let \(W\) be a finite rewriting world and let \(m\) be reachable from \(m_0\).
1. If \(Q\) is a trap with \(m_0(Q)>0\), then \(m(Q)>0\) for every reachable
   \(m\), under every legal history (no fairness assumption).
2. If \(Q\) is a siphon with \(m_0(Q)=0\), then \(m(Q)=0\) for every reachable
   \(m\); an empty siphon can never be re-marked by any legal history.
3. If \(y\) is a P-invariant with support \(Q\), then \(Q\) is both a trap and a
   siphon, and \(y^T m=y^T m_0\) is constant on reachable markings.
4. Traps (respectively siphons) are closed under union. Every trap contains a
   minimal trap; every siphon contains a unique maximal trap (possibly empty).
   Intersections of traps or siphons need not be traps or siphons.
*Proof.* (1) Induct on firings. Suppose \(m(Q)>0\) and \(m\xrightarrow{e}m'\).
If \(e\) consumes no token from \(Q\), then \(m'(Q)\ge m(Q)>0\). If \(e\)
consumes from \(Q\), then the trap condition gives at least one output in
\(Q\); since \(m\) enables \(e\), all consumed tokens are available and the
remaining tokens in \(Q\) are nonnegative, so \(m'(Q)\ge 1\). (2) Dually: at a
marking with \(m(Q)=0\), any event consuming from \(Q\) is disabled, and any
event producing into \(Q\) would have to consume from \(Q\) by the siphon
condition; hence no firing can add a token to \(Q\). (3) \(0=y^TC(\cdot,e)=
\sum_p y_p(O_e(p)-I_e(p))\). If \(O_e\cap Q\neq\emptyset\), the positive term
on \(Q\) must be balanced by a negative term on \(Q\), because outside \(Q\)
all coefficients are zero; hence \(I_e\cap Q\neq\emptyset\), so \(Q\) is a
siphon. If \(I_e\cap Q\neq\emptyset\), similarly some \(O_e\cap Q\neq\emptyset\),
so \(Q\) is a trap. The weighted sum is conserved because
\(y^Tm'=y^Tm+y^TC(\cdot,e)=y^Tm\). (4) Union closure: a consumer from
\(Q_1\cup Q_2\) consumes from some \(Q_i\) and returns into that \(Q_i\);
dually for siphons. Finiteness gives minimal traps. For a siphon \(S\), the
union of all traps contained in \(S\) is again a trap contained in \(S\) (union
closure), hence is the unique maximal such trap. Intersection failures are
witnessed by `W_trap_intersection` and `W_siphon_intersection` below. ∎

These are the standard Petri-net statements (Heiner et al. 2008, Def. 9,
pp. 236–237; Esparza 2019, Props. 4.4.2, 4.4.8 and §4.4; for P-invariants
Esparza 2019, Prop. 4.3.2, and Heiner et al. 2008, p. 237: "The support of a
P-invariant is structural deadlock and trap at the same time. But caution: not
every place set which is a structural deadlock as well as a trap is a
P-invariant"). Exact enumeration confirms every reported support is trap and
siphon and that every siphon contains a unique maximal trap. The converse
failure is explicit: `W_common_no_pinv` has proper marked minimal
trap+siphon `{x,y}` but **no** positive P-invariant on that support (the only
P-invariant support is the inert place `s`); indeed \(y=(u,v)\) on `{x,y}`
would require \(2u-v=0\) and \(-u+2v=0\), forcing \(u=v=0\).

**Proposition 2 (Interaction-extension criterion).** Let \(W'\) be obtained
from \(W\) by adding one event \(e\) on the same place set, with existing
events unchanged. For a nonempty \(Q\):
- \(Q\) is a trap of \(W'\) iff \(Q\) is a trap of \(W\) and
  \((I_e\cap Q\neq\emptyset\Rightarrow O_e\cap Q\neq\emptyset)\);
- \(Q\) is a siphon of \(W'\) iff \(Q\) is a siphon of \(W\) and
  \((O_e\cap Q\neq\emptyset\Rightarrow I_e\cap Q\neq\emptyset)\);
- \(Q\) is product-closed in \(W'\) iff it is product-closed in \(W\) and
  \(\operatorname{supp}(I_e)\subseteq Q\Rightarrow
  \operatorname{supp}(O_e)\subseteq Q\).
*Proof.* Immediate from Definitions 3 and 5 by checking the new event. ∎

Thus an added interaction preserves a trap exactly when every new consumer of
\(Q\) returns a token to \(Q\); adding a source that produces into \(Q\) from
outside preserves the trap but destroys \(Q\) as a siphon. Exact table from
`W_osc` (support \(Q=\{a,b\}\)):

| added event | consumes \(Q\)? | produces into \(Q\)? | trap after | siphon after | product-closed after |
|---|---:|---:|---:|---:|---:|
| `grow: a -> a+c` | yes | yes | **yes** | yes | **no** |
| `leak: a -> c` | yes | no | **no** | yes | no |
| `source: s -> a` | no | yes | yes | **no** | yes |

Consequences: (i) `W_add_preserves` (adding `grow`) keeps `{a,b}` a marked
trap/siphon while producing new place `c`, but is not product-closed;
(ii) `W_add_destroys` (adding `leak`) destroys the trap and reaches a dead
terminal `c`, so adding an interaction can annihilate a previously
scheduler-independently persistent organization; (iii) `W_trap_not_siphon`
(external source) keeps the trap but breaks siphon closure. This is the
foundation's sharpest answer to "what does sustained organization require of
interactions?": any new event that consumes from a persistent support must
return into it, if trap persistence is to survive all schedules.

**Proposition 3 (State equation is necessary, not sufficient).** In
`W_state_gap` (\(P=\{x,y,r\}\), \(m_0=\{r:1\}\), \(t_1:y\to2x\),
\(t_2:x\to2y\)), the firing vector \(x=(t_1:1,t_2:1)\) satisfies
\(m_0+Cx=\{x:1,y:1,r:1\}\) with nonnegative integer coefficients, but neither
event is initially enabled; the only reachable marking is \(m_0\). Hence a
nonnegative integer state-equation solution does not certify a causal history.
This is the standard marking-equation limitation (Esparza 2019, Lemma 4.2.4,
Prop. 4.2.8, Remark 4.2.10; also the ETH Petri-net lecture notes read in this
session state explicitly that the incidence matrix gives necessary but not
sufficient conditions). Exact check: `W_state_gap` has one reachable marking
and the target is not among them.

**Proposition 4 (Trap persistence is sufficient but not necessary at a fixed
marking).** In `W_latent` (\(P=\{p,q\}\), \(m_0=\{p:1\}\),
\(e:p+q\to q\)), the only reachable marking is \(m_0\); \(p\) is marked in
every reachable marking. Nevertheless \(\{p\}\) is not a trap (the event
consumes `p` and produces only `q`), and the only minimal trap is `{q}`,
unmarked. Thus exact fixed-marking persistence can hold because a consumer is
permanently disabled, even though no place-level trap certificate exists. A
structural trap is sufficient, not necessary; reachability/coverability
remains irreducible. (The standard marking-equation semi-decision limitations
mirror this on the algebraic side.)

**Proposition 5 (Product closure and trap persistence are independent).**
- `W_product_closed_not_trap`: \(Q=\{a,b\}\) with `r1:a->b`,
  `r2:a+x->c`; \(Q\) is product-closed (the only event with inputs entirely in
  \(Q\) is `r1`, whose output is in \(Q\)) and is a marked siphon, but is not a
  trap: the joint event `r2` with external cofactor `x` consumes `a` and
  produces outside \(Q\). In the reachable branch firing `r2`, \(Q\) empties
  permanently; firing `r1` reaches `b+x`. Thus a COT-closed set can be
  irreversibly emptied by a joint event with an external partner.
- `W_add_preserves`: \(Q=\{a,b\}\) with `r1:a->b`, `r2:b->a`,
  `grow:a->a+c`; \(Q\) is a marked trap/siphon but not product-closed because
  `grow` has all inputs in \(Q\) and outputs outside \(Q\).
Hence COT-style product closure (Dittrich & Speroni di Fenizio 2007, Def. 3,
and Def. 13 organization = closed + self-maintaining flux) is neither
necessary nor sufficient for RCR trap persistence. This sharpens the
comparison between static closure and interaction-safe maintenance.

**Proposition 6 (Fairness-relative recurrence and generativity).**
(a) `W_fair`: \(P=\{a,b,c\}\), \(m_0=\{a:1\}\), events
`r1:a->b`, `r2:b->a`, `r3:a->c`, `r4:c->a`. Its only minimal trap is
\(Q=P\), marked; the reachable terminal SCC has 3 states. The cycle
`a -r1-> b -r2-> a` is weakly fair and avoids `r3`/`r4`: \(r_3\) is enabled at
`a` infinitely often but never continuously (disabled at `b`), so weak
fairness admits it; strong fairness forbids it because `r3` is enabled
infinitely often and never fires. Exhaustive simple-cycle enumeration of the
`r3`-avoiding reachable subgraph gives the single cycle `a<->b`, which enables
`r3` at `a`. Hence every infinite strongly fair history fires `r3`, then
`r4`, and all places in `P` are produced infinitely often; the only marked
minimal trap is a sustaining witness under strong fairness and under a
positive kernel, but **not** under weak fairness (the weak-fair `r1,r2` cycle
never produces `c`). In particular a marked trap is support-level, not
place-level, persistence.
(b) `W_generate`: \(P=\{a,b,c,d\}\), \(m_0=\{a:2\}\), events
`r1:a->b`, `r2:b->a`, `g:a+b->a+c`, `s1:c->d`, `s2:d->c`. Minimal traps are
`{a,b}` and `{c,d}`; `{a,b}` is marked initially, `{c,d}` is not. There are 7
reachable markings and one terminal SCC of 4 states. The generative word
`r1,g` reaches `a=1,c=1`, marking both cores. Every `g`-avoiding simple cycle
of the reachable graph (`b=2 <-> a+b` and `a+b <-> a=2`) enables `g` at the
`a+b` state, so every infinite `g`-avoiding run enables `g` infinitely often;
strong fairness forces `g`, and a positive kernel fires it almost surely.
Weak fairness admits the `r1,r2` cycle starting at `a=2`, which avoids `g`.
Thus cumulative appearance of the new minimal trap `{c,d}` is forced by strong
fairness / typical positive dynamics but can be avoided by a weak-fair
scheduler. All five events conserve total token count (P-invariant support
\(P\), total 2); `Q={a,b}` is trap+siphon but not itself a P-invariant support
because `g` transfers one token from `Q` to `c`. Ablating the initial `Q`
tokens (`a:2 -> 0`) leaves only the zero marking, so `{c,d}` is unreachable
without `Q`. `Q` remains a trap after `g` (the event returns `a` to `Q`), and
`{c,d}` is a trap, not a siphon (it can be filled by `g` without consuming
from it). This is the exact generative-profile witness; it is not a nested
growth of a single minimal trap (minimal traps are incomparable).
(c) `W_generate` also shows weak fairness can preserve `Q` without forcing
`Q'`: the weak-fair `r1,r2` cycle has marking changes and produces `a,b`
infinitely, so `Q` is sustaining, while `Q'` stays unmarked on that run. In
the same world strong fairness / positive typicality add `Q'`.

**Proposition 7 (Exact minimal model in a declared small class).** In the
class of single-token ordinary worlds with \(|P|\le2\), \(|E|\le2\), and events
of the form \(p\to q\) (self-loops allowed; labeled), there are **24 worlds**.
Exactly **2** have a reachable marking-changing directed cycle—the two
labelings (\(m_0=a\) and \(m_0=b\)) of the event set
\(\{a\to b,b\to a\}\), i.e. one oscillator up to relabeling. No one-place world
and no one-event world in the class has marking-changing activity. `W_osc`,
with 2 places, 2 events and 1 token, therefore attains the minimum resources
for a nondegenerate active marked trap in this declared class. This is a
class-relative minimality statement, not a claim that no smaller notion of
"organization" exists; `W_static` has the degenerate one-place marked trap with
no activity, and `W_noise` has activity with constant marking.

**Proposition 8 (No scalar verdict; exact counterexample set).**
The profile is not reducible to one number; the exact worlds give formal
counterexamples:
- `W_static`: marked trap + P-invariant, no events, no infinite history.
- `W_noise`: marked trap + P-invariant + fair cycles of events, but every
  periodic cycle has constant marking (`nondegenerate=false`).
- `W_osc`: minimal nondegenerate active oscillator, no new trap/core.
- `W_fair`: marked minimal trap and nondegenerate active cycles, but
  self-production of all trap places depends on strong fairness; no new trap.
- `W_die`: conserved total P-invariant `{a,b}` and an acyclic transition to a
  dead terminal, no marked minimal trap.
- `W_common_no_pinv`: proper marked minimal trap+siphon `{x,y}`, active
  unbounded dynamics, **no** P-invariant on that support.
- `W_add_preserves`: marked trap/siphon `{a,b}` not product-closed, produces
  new inert place `c`.
- `W_product_closed_not_trap`: product-closed marked siphon not a trap,
  drained by an external-cofactor event.
- `W_seed_gap`: trap+siphon+P-invariant support exists structurally but is an
  initially empty siphon, unreachable from \(m_0\).
- `W_latent`: place persists in all reachable markings without a place-level
  trap certificate.
- `W_state_gap`: state-equation solution for an unreachable marking.
- `W_trap_intersection` / `W_siphon_intersection`: trap/siphon intersection
  failure.
No single scalar of activity, persistence, bound, invariant count or
reachability score classifies these worlds consistently; the profile vector is
necessary.

## 3. Exact models and tables

All 18 worlds, their exact structural profiles, incidence matrices and
reachability/terminal-SCC data (where finite), together with the selected
cycle/fairness, extension, state-equation, generativity and accessibility
records, are in `data/rcr_exact_results.json`. The following table summarizes
the load-bearing exact values (minimal traps, minimal siphons, P-invariant
supports, reachable state count/terminal SCC count, and main lesson). In the
table, `—` means the set is empty; `unbounded` means no full reachability
enumeration is attempted (only structural and finite-prefix claims).

| world | P/E | minimal traps | minimal siphons | P-invariant supports | reachable / terminal SCCs | main exact lesson |
|---|---|---|---|---:|---:|---|
| `W_static` | 1/0 | `{c}` | `{c}` | `{c}` | 1 / 1 | marked trap without activity |
| `W_noise` | 1/2 | `{a}` | `{a}` | `{a}` | 1 / 1 | fair self-loop activity, no marking change |
| `W_vanish` | 1/1 | — | `{a}` | — | 2 / 1 | empty terminal state; no nonempty trap |
| `W_die` | 2/1 | `{b}` (unmarked) | `{a}` | `{a,b}` | 2 / 1 | conserved token, dead terminal, no marked minimal trap |
| `W_osc` | 2/2 | `{a,b}` marked | `{a,b}` | `{a,b}` | 2 / 1 (2 states) | minimal active oscillator |
| `W_seed_gap` | 3/3 | `{c}`, `{a,b}` | `{c}`, `{a,b}` | `{c}`, `{a,b}`, `{a,b,c}` | 1 / 1 | structurally closed pair is empty siphon, unreachable |
| `W_fair` | 3/4 | `{a,b,c}` marked | `{a,b,c}` | `{a,b,c}` | 3 / 1 (3 states) | weak vs strong fairness; trap support-level |
| `W_latent` | 2/1 | `{q}` (unmarked) | `{p}`, `{q}` | `{q}` | 1 / 1 | fixed-marking persistence without trap certificate |
| `W_state_gap` | 3/2 | `{r}`, `{x,y}` | `{r}`, `{x,y}` | `{r}` | 1 / 1 | state-equation solution not reachable |
| `W_common_no_pinv` | 3/2 | `{s}`, `{x,y}` marked | `{s}`, `{x,y}` | `{s}` | unbounded | proper marked trap+siphon with no P-invariant support |
| `W_add_preserves` | 3/3 | `{c}`, `{a,b}` marked | `{a,b}` | `{a,b}` | unbounded | trap not product-closed; trap-preserving extension |
| `W_add_destroys` | 3/3 | `{c}` (unmarked) | `{a,b}` | `{a,b,c}` | 3 / 1 (terminal c) | leak destroys trap; terminal extinction |
| `W_product_closed_not_trap` | 4/2 | `{b}`, `{c}` | `{a}`, `{x}` | `{c,x}`, `{a,b,c}`, `{a,b,c,x}` | 3 / 2 | product-closed `{a,b}` not trap; external-cofactor drain |
| `W_trap_not_siphon` | 3/3 | `{a,b}` marked | `{s}` | `{a,b,s}` | 5 / 1 (3 states) | trap not siphon; external source |
| `W_siph_not_trap` | 3/2 | `{b}`, `{c}` | `{a}` | `{a,b,c}` | 3 / 2 | marked siphon not trap; emptied irreversibly |
| `W_generate` | 4/5 | `{a,b}` marked, `{c,d}` unmarked | `{a,b}` | `{a,b,c,d}` | 7 / 1 (4 states) | generative profile; ablation; fairness |
| `W_trap_intersection` | 3/1 | `{a}`, `{b}` | `{x}` | `{x,a}`, `{x,b}`, `{x,a,b}` | 2 / 1 | `{x,a}`, `{x,b}` traps; intersection `{x}` not trap |
| `W_siphon_intersection` | 3/1 | `{x}` | `{a}`, `{b}` | `{x,a}`, `{x,b}`, `{x,a,b}` | 1 / 1 | `{x,a}`, `{x,b}` siphons; intersection `{x}` not siphon |

Exact values not in the table:
- `W_generate`: generative word `["r1","g"]`, state `{"a":1,"c":1}`; Q2
  unmarked initially and unmarked after ablating initial Q tokens (ablated
  reachable state count 1: all zero); shortest distances `m0 -> {a:1,c:1} = 2`,
  `m0 -> {a:1,d:1} = 3`, `{a:1,c:1} -> m0` unreachable.
- `W_state_gap`: firing vector `(t1,t2)=(1,1)` gives target
  `{x:1,y:1,r:1}` exactly; reachable states `[{r:1}]` only.
- `W_die`: shortest `{a:1}->{b:1}=1`; `{b:1}->{a:1}` unreachable
  (`None`). `W_fair`: `{a:1}->{c:1}=1`, `{c:1}->{b:1}=2`. `W_seed_gap`:
  `{c:1}->{a:1}` unreachable. `W_osc`: both directions distance 1.
- `W_common_no_pinv`: every firing of `p1` or `p2` increases total token
  count by 1; both events are enabled at \(m_0=\{x:2,y:2,s:1\}\), and `s` is
  inert. P-invariant supports are only `["s"]`; exact weights on `s` are
  automatically `1` (constant count 1).

## 4. Counterexamples and boundary map

The exact worlds delimit the foundation; all are retained in the artifact
rather than hidden.

- **C1 — Marked trap is not activity.** `W_static` has `{c}` as marked
  trap/siphon/P-invariant support, but no events and one terminal marking.
  Calling a trap an organization would classify a crystal as organized.
- **C2 — Activity is not enough; noise is not turnover.** `W_noise` has two
  enabled events at every state and an infinite fair history firing both, but
  every marking is `{a:1}`; `nondegenerate=false`. A scalar counting events
  would rank it arbitrarily high. `W_osc` has two distinct markings and
  `nondegenerate=true`, while still having no new distinction or trap growth.
- **C3 — Conservation is not active self-maintenance.** `W_die` has P-invariant
  support `{a,b}` (total token constant 1), yet the only terminal marking is
  `{b:1}` with no enabled event and no marked minimal trap. The token is
  preserved, but the organization is dead. Conversely `W_common_no_pinv` is
  active/unbounded with no P-invariant on its core `{x,y}`: conservation is not
  necessary for a sustaining witness either.
- **C4 — Marked trap+siphon does not imply a linear reservoir.**
  `W_common_no_pinv` has proper minimal trap+siphon `{x,y}` marked initially
  (`x=2,y=2`) and no positive `y` on `{x,y}` with `y^T C=0`; the only
  P-invariant support is inert `s`. This separates combinatorial closedness
  from quantitative conservation. (Heiner et al. 2008, p. 237 states the
  support implication and warns that the converse fails; `W_generate` also
  has `{a,b}` trap+siphon but not a P-invariant support, while the full
  support `{a,b,c,d}` is.)
- **C5 — Reservoir structure does not imply reachability/grounding.**
  `W_seed_gap` has `{a,b}` both a P-invariant support and a trap+siphon, hence
  a static closed self-maintaining pair in the flux/support sense, but it is
  an initially empty siphon: no legal history can mark it. Its only reachable
  marking is `m0={c:1}` (with inert self-loop `c->c`). This is RCR's
  groundedness gap; it is distinct from H1/OCS's gluing obstruction and from
  H2/CSM's quench or absorption extinction.
- **C6 — Trap vs product closure.** `W_product_closed_not_trap` has marked
  product-closed `{a,b}` that is a siphon but not a trap; the external-cofactor
  event `r2:a+x->c` drains `a` and can empty `{a,b}` irreversibly (in the
  `r2` branch, terminal `c`). `W_add_preserves` has marked trap `{a,b}` that
  is not product-closed (`grow:a->a+c`). COT closure and trap persistence are
  logically independent; neither alone implies the other.
- **C7 — Trap and siphon are independent; union closed but intersection not.**
  `W_trap_not_siphon`: `{a,b}` is a marked trap but not a siphon because the
  external source `s->a` produces into it without consuming from it; `s` is a
  vacuous siphon. `W_siph_not_trap`: `{a,b}` is a marked siphon but not a
  trap; `out:a->c` empties it, and it stays empty forever. `W_trap_intersection`
  has traps `{x,a}` and `{x,b}` whose intersection `{x}` is not a trap;
  `W_siphon_intersection` has siphons `{x,a}` and `{x,b}` whose intersection
  `{x}` is not a siphon. Union closure held in every enumerated world, as
  proved; intersection closure is false.
- **C8 — Trap persistence is not necessary at a fixed marking.** `W_latent`:
  `p` is positive in every reachable marking (only `m0={p:1}`), although `{p}`
  is not a trap and no minimal trap is marked. Reachability/disablement, not
  structural trap closure alone, decides fixed-marking persistence.
- **C9 — State equation is not causal reachability.** `W_state_gap`: the
  nonnegative integer vector `(1,1)` satisfies the marking equation for
  `{x:1,y:1,r:1}`, but every event needs a token absent from `m0={r:1}`, so no
  nonempty event sequence exists.
- **C10 — Fairness-relative extinction and generativity.** `W_fair`: the
  weak-fair `r1,r2` cycle keeps `a` or `b` forever and produces them
  infinitely, but never produces `c`; the only marked minimal trap is the whole
  `{a,b,c}`, which is therefore not self-producing under weak fairness. Under
  strong fairness every `r3`-avoiding cycle enables `r3` at `a`, forcing `r3`
  and then `r4`; a positive kernel yields the same almost surely. `W_generate`:
  weak fairness admits `r1,r2` avoiding `g`; every `g`-avoiding simple cycle
  enables `g` at `a+b`, so strong fairness forces the generative step, and a
  positive kernel yields it a.s.; the step is ablated when initial `Q` tokens
  are removed. Thus extinction/growth verdicts are scheduler- and
  quantifier-relative even for a fixed finite net.
- **C11 — Adding an interaction can destroy maintenance; preserving trap
  imposes a closure condition.** `W_osc` starts with marked trap/siphon
  `{a,b}`; adding `grow:a->a+c` preserves it (table in Prop. 2), adding
  `leak:a->c` destroys it and reaches terminal `c` (`W_add_destroys`), and
  adding an external source `s->a` preserves trap but breaks siphon
  (`W_trap_not_siphon`). New events that consume from a persistent support
  without returning into it are inadmissible if trap persistence is to hold
  for all schedules.
- **C12 — "Irreversible" extinction is relative to declared rules.** An empty
  siphon cannot be re-marked by any firing in the fixed world; but adding a
  new event that produces into it from outside would destroy its siphon status
  (Prop. 2 dual). `W_seed_gap` and `W_siph_not_trap` are irreversible under
  their declared rule sets only; no claim is made that external insertion of
  new rules is impossible.
- **C13 — Whole-net traps are trivial.** In any world with no event that
  consumes without producing (e.g. any net with nonempty outputs and inputs in
  the full place set), the full set \(P\) is both trap and siphon. Therefore
  `P` marked is not informative; the exact profiles above use minimal traps,
  proper supports and inert places explicitly. `W_common_no_pinv` includes
  inert `s` to make the trap `{x,y}` proper and non-vacuous.
- **C14 — Minimal cores cannot nest; cumulative growth is profile growth.**
  Minimal traps are an antichain (Prop. 1/finite poset); `W_generate` adds an
  incomparable minimal trap `{c,d}` rather than enlarging `{a,b}`. No nested
  chain of minimal traps can witness cumulative depth in a fixed finite world;
  growth must be measured by new cores/reservoirs/interfaces, not a single
  support chain.
- **C15 — No scalar verdict; no data-mining target.** The exact list C1–C14
  pairs worlds with identical simple summaries but opposite RCR profiles:
  `W_static`/`W_noise` (same trap/invariant, different activity and
  degeneracy), `W_osc`/`W_noise` (both active, different marking change),
  `W_die`/`W_common_no_pinv` (both conserved/active in opposite senses),
  `W_add_preserves`/`W_product_closed_not_trap` (closure vs trap), and
  `W_seed_gap`/`W_osc` (structural trap/invariant vs grounding). Any single
  scalar collapses at least one pair.

## 5. Operational comparison to extinction and geometry questions

### 5.1 Extinction

RCR separates five notions that are often conflated:

1. **Structural extinguishability of a support.** A nonempty trap marked at
   \(m_0\) cannot be emptied by any legal history (Prop. 1.1). This is a
   scheduler-independent certificate: no fairness, stochastic kernel or repair
   policy is needed. A support that is not a trap may still be non-emptiable
   at a particular marking because its consumer is permanently disabled
   (`W_latent`), so structural non-trap is not a theorem of possible
   extinction.
2. **Irreversible extinction of a support.** A siphon empty at a reachable
   marking can never be re-marked in the fixed world (Prop. 1.2). `W_seed_gap`
   has `{a,b}` empty from the start; `W_siph_not_trap` has marked `{a,b}`
   emptied by `out` and permanently dead; `W_die` has siphon `{a}` emptied by
   the single event; `W_vanish` has siphon `{a}` emptied into the empty
   marking. This is the RCR analogue of an absorbing extinction class, but
   structural and deterministic: it is the empty siphon, not a probability
   of absorption. Under a declared stochastic kernel it yields absorption
   probability 1 for that support; under nondeterministic semantics it is an
   exclusion from every history.
3. **Role extinction / deadlock.** A place can become permanently zero while
   the whole token count is conserved (`W_die`: terminal `b`, no enabled
   event); a terminal marking with no enabled event is a deadlock (Heiner et
   al. 2008, Def. 5), even if a P-invariant still conserves tokens. `W_static`
   is also dead from the start but has no prior active history; `W_die` has a
   history that consumes the last `a` and leaves only inert `b`. The profile
   records terminal SCCs and the reachable empty siphons, distinguishing
   quiescent crystal from post-loss terminal.
4. **Fairness-relative / typical extinction.** `W_fair`'s weak-fair `r1,r2`
   cycle avoids `c` forever while `a,b` recur; the trap is whole `{a,b,c}`, so
   under weak fairness no sustaining witness for the whole trap exists. Under
   strong fairness or a positive kernel, `c` is produced infinitely. In
   `W_generate`, the weak-fair `r1,r2` cycle avoids `Q'={c,d}`, while strong
   fairness/positive kernel forces `g` and `Q'` (exact finite checks above).
   Hence extinction of a distinction/pattern can be scheduler-relative even
   when a support is never structurally emptied; RCR reports the quantifier,
   never a single "extinct" scalar.
5. **Interaction-induced extinction.** In `W_add_destroys` the added leak event
   converts the formerly persistent trap `{a,b}` into a non-trap and opens a
   legal path to the dead terminal `c`. The extension criterion (Prop. 2)
   states exactly when a new interaction is compatible with trap/siphon
   persistence; this is the operational answer to whether an organization can
   interact with a new process without necessarily annihilating itself.

The structural layer is prior to rates: in a finite world with a declared
stochastic damage kernel, trap/siphon facts give support-level zero-one
statements (never empty / never re-markable) while the kernel determines
probabilities and expected times. RCR does not replace Round-2 Program A's
extinction scaling; it supplies certificates that constrain what any such
stochastic analysis can observe. The distinction between logical viability
(what is excluded by structure/rules) and evolutionary selection (a
distribution over worlds) is preserved: no probability over worlds or
reproduction mechanism is assumed.

### 5.2 Geometry and causal accessibility

RCR has no spatial geometry primitive. Four layers are still separated:

- **Supplied rule incidence.** The bipartite place–event graph and incidence
  matrix \(C\) are the declared potential structure. This is a rewriting rule
  table, not a lattice or metric; its "diameter" is undefined.
- **Structural maintenance cores.** Traps/siphons/P-invariant supports and
  minimal traps are algebraic/combinatorial features of that rule table. They
  are invariant under event relabeling and independent of firing schedule, but
  relative to the declared rule set and chosen support.
- **Realized causal accessibility.** The reachable marking graph and its SCCs
  are generated by legal event composition. Directed shortest firing-word
  length is an effective causal accessibility, not a metric: directed,
  potentially asymmetric and often non-reflexive between classes. Exact
  witnesses: `W_die` has distance 1 from `{a:1}` to `{b:1}` and no path back;
  `W_generate` has distance 2 from \(m_0\) to `{a:1,c:1}` (word `r1,g`), distance
  3 to `{a:1,d:1}` (`r1,g,s1`), and no path from `{a:1,c:1}` back to \(m_0\);
  `W_seed_gap` has structural trap/siphon/P-invariant `{a,b}` but causal
  distance infinity from \(m_0=\{c:1\}\); `W_fair` has `a->c` distance 1 and
  `c->b` distance 2; `W_osc` has both directions distance 1.
- **Observer/fairness-recovered structure.** Which recurrent states/places are
  seen depends on the declared scheduler class and on what is read: `W_fair`
  under weak fairness can keep only `{a,b}` recurrent even though the terminal
  SCC of the whole graph has 3 states; `W_generate` under weak fairness can
  remain in the 3-state pre-`g` region though `g` is reachable and the terminal
  SCC has 4 states. No observer-independent geometry beyond the declared
  transition system and quantifier is claimed.

Low diameter is not spatial dimension: `W_fair`'s terminal SCC has 3 states and
directed diameter 2; `W_generate`'s terminal SCC is a product of two 2-state
oscillators (4 states, diameter 2); `W_osc` has directed diameter 1. These are
tiny event-count diameters, not a representation of one-dimensional space.
If sites/localities are later added, they must be an extra explicit
specialization; RCR makes no "fast global communication = dimension" claim.
The reachable geometry is endogenous in the precise sense that adding a rule
changes accessibility and cores (Prop. 2, `W_add_destroys` vs `W_add_preserves`,
`W_generate`); it is not a physical curvature or metric response.

## 6. Comparison with Round-2 H1/H2 and Round-1 formalisms

| Foundation | Primitive object | Maintenance criterion | Extinction/obstruction | Geometry layer | Distinct expressivity |
|---|---|---|---|---|---|
| **Round-2 H1 OCS** | finite probes, supplied compatibility cover, Set-valued behavior presheaf, restriction maps | locally compatible population with nonempty global section/extension; existential repair grades | failure of global section (compatible but no global realization); cover-relative cohomology \(H^1\) on affine restrictions | declared compatibility complex; cover-relative holonomy | contextual/global gluing obstructions, one-probe indistinguishability, cover relativity |
| **Round-2 H2 CSM** | finite state set, rate law, declared process measure, stationary current, cycle affinity/EPR, committor | differentiated flow-closed current-supported organization + repair committor | absorption extinction, quench extinction, role-dependent lifetime | potential support, active current orientation, hitting times, observer lumpability | time-asymmetric stationary drive, entropy production, measure/reference dependence |
| **H3 RCR (this note)** | finite places, multiset events, markings, incidence matrix; no supplied cover/rates | marked trap (scheduler-independent support) + self-producing nondegenerate recurrent history at declared fairness; P-invariant reservoir; generative profile | empty siphon (irreversible), non-trap leak, deadlock, fairness starvation, state-equation gap, trap-not-necessary latent persistence | incidence rule table; structural cores; reachable marking graph/SCCs; fairness/observer-relative recurrent support | exact trap/siphon/P-invariant certificates, interaction-extension condition, minimal-trap antichain, state-equation vs reachability separation |
| **Round-1 DEW/COT** | multiset rewriting/DEW histories; COT closed+self-maintaining species sets with flux | recurrent support, productive closure, co-realization, fairness/repair profiles; COT flux | schedule-dependent support loss; COT grounding gap | supplied local-event topology/transition graph | history/scheduler/fairness and repair profiles; COT static organization theory |

The three Round-2/3 foundations are not reductions of each other, and the exact
worlds locate the disagreements.

- **RCR vs H1/OCS.** OCS's primitive failure is *local compatibility without a
  global section*: every declared context is realized, pairwise restrictions
  agree, but no global behavior realizes all contexts (`NNN` in the H1 note).
  RCR's closest failure, `W_seed_gap`, is different: `{a,b}` is a global
  trap+siphon+P-invariant support with a closed self-maintaining flux, but it
  is an initially empty siphon and causally unreachable. In OCS terms there is
  no gluing failure; in RCR terms there is no causal path from the initial
  marking. `W_state_gap` is a third failure: an algebraic global target
  satisfies the state equation but no causal ordering realizes it. Thus
  gluing failure (H1), algebraic-vs-causal ordering failure (RCR), and
  drive/stationarity failure (H2) are distinct axes. Removing a context in OCS
  changes an obstruction (cover relativity); removing/adding a rule in RCR
  changes traps/siphons/reachability (Prop. 2). Neither framework's
  obstruction is a shadow of the other's.
- **RCR vs H2/CSM.** CSM is probabilistic and current-based: it distinguishes
  a rate law from its time reversal via affinity/current orientation and
  computes committors/EPR. RCR is nondeterministic and support-based: it sees
  only the rule/support structure and scheduler/fairness quantifiers. Exact
  disagreement: `W_osc` is an RCR sustaining active marked trap (2-state
  cycle `a<->b`), but any two-state Markov rate lift with positive rates
  `w(a,b)>0,w(b,a)>0` is detailed balanced (only cycle `a->b->a` has affinity
  \(\ln(w_{ab}/w_{ba})+\ln(w_{ba}/w_{ab})=0\); H2 note Prop. 1 / Lemma 1), so
  CSM has zero stationary current and does not count it as current-supported
  self-maintenance. Conversely a driven 3-state cycle and its time reversal
  have the same RCR rule support (RCR cannot distinguish orientation) while
  H2 certifies opposite active-current orientations. Neither verdict is a
  defect of the other: RCR asks what structure makes a support
  nonextinguishable by any schedule; H2 asks what probabilistic current
  maintains and repairs it. RCR's empty siphon is a deterministic pre-rate
  constraint; H2's quench extinction (`R2` still concentrated but zero
  current) is a reference-relative probabilistic/dynamical distinction.
- **RCR vs Round-1 DEW/COT.** RCR is a specialization/structural enrichment of
  the multiset-rewriting lineage, not a new invention of rewriting. DEW
  already defined histories, recurrent supports, scheduler classes,
  productive closure and repair; RCR adds the exact trap/siphon/P-invariant
  calculus, the extension criterion, the minimal-trap antichain and exact
  minimal/counterexample worlds. `W_seed_gap` echoes DEW's `W_loop` groundedness
  gap and COT's organization-versus-generator distinction
  (Dittrich & Speroni di Fenizio 2007, Defs. 11–13 and §4.3.3); `W_product_closed_not_trap`
  and `W_add_preserves` sharpen the COT closure comparison (COT Def. 13
  organization = closed + self-maintaining flux): closure is independent of
  trap persistence and of causal accessibility. No novelty is claimed for
  COT, RAF/CAF, traps, siphons or P-invariants; the package and exact
  counterexample set are offered for cross-foundation testing. No claim is
  made that RCR captures biological function, differentiation or agency.

## 7. Verification record

Artifacts (all under
`experiments/spontaneous_organization/round3/h_foundations/`):

- `rcr_core.py` — exact world definitions, trap/siphon enumeration, P-invariant
  conic feasibility, reachability graph/SCC, cycle/fairness profiles,
  one-token minimality enumeration;
- `run_rcr.py` — deterministic generator of `data/rcr_exact_results.json`;
- `verify_rcr.py` — independent JSON-only verifier: brute-force structural
  enumeration, extreme-ray P-invariant support enumeration (independent of the
  cone-feasibility algorithm in the generator), independent BFS/SCC, cycle
  simulation, extension/state-equation/generativity/accessibility checks;
- `tests/test_rcr.py` — 19 pytest regression tests;
- `data/rcr_exact_results.json` — exact committed data;
- `H3_RCR_README.md` — file map and headline results.

Commands run from
`experiments/spontaneous_organization/round3/h_foundations/` (final JSON
SHA-256 `bcd06810ca8eb67f1f10b3649d3b562bd092492fd974fd5f783a408e9c720502`):

```bash
PYTHONDONTWRITEBYTECODE=1 python3 run_rcr.py
PYTHONDONTWRITEBYTECODE=1 python3 verify_rcr.py
PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q tests/test_rcr.py
```

Results: generator writes the JSON deterministically; verifier prints
`ALL CHECKS PASSED: 609 exact checks across 18 worlds`; pytest reports
`19 passed`. The verifier shares only world definitions from the committed
JSON, not the generator's algorithms, so it catches implementation errors,
not modeling-choice errors. It does not constitute an independent external
audit; no Lean formalization was produced (no external audit loop was run for
this H3 note, and no claim of formal proof is made). `W_common_no_pinv` and
`W_add_preserves` are unbounded and are not enumerated globally; their claims
are structural plus exact finite-prefix/ablation facts. Counts (18 worlds, 24
minimal-class worlds, 609 checks, 19 tests) are scaffolding, not scientific
progress.

## 8. Related work and what was actually read

Status labels: **[full]** = primary text read in this session (definitions/
sections/pages listed); **[notes]** = author lecture notes or dissertation
read in full at cited sections; **[abstract/metadata]** = abstract/record only,
not used for technical claims; **[repo]** = internal prior note read for
comparison.

- **Heiner, M., Gilbert, D., & Donaldson, R. (2008).** *Petri Nets for Systems
  and Synthetic Biology.* In SFM 2008, LNCS 5016, Springer, pp. 215–264.
  DOI `10.1007/978-3-540-68894-5_7`; PDF read from
  `https://www.cs.rice.edu/~nakhleh/COMP572/Material/PetriNets.pdf`.
  **[full]** Read Def. 1–2 (Petri net syntax/firing rule, pp. 221–222),
  Def. 8 (P/T-invariants, p. 230) and interpretations (pp. 231–232),
  Def. 9 (structural deadlocks/traps, pp. 236–237), the properties on p. 237
  (union closure, minimal/maximal traps, unique maximal trap in a structural
  deadlock, P-invariant support is trap and siphon with converse caution),
  Def. 10 (deadlock-trap property), Theorem 1 (relations to liveness,
  including Commoner's theorem, p. 238), Def. 11/reachability graph and
  terminal-SCC liveness criterion (pp. 239–240). Used for Definitions 3–4, 6
  and Prop. 1; all technical statements attributed to pages/sections read.
- **Esparza, J. (2019).** *Petri Nets* (lecture notes), June 18, 2019.
  `https://www.cse.iitb.ac.in/~akshayss/courses/cs735/Esparza-lecture-notes.pdf`.
  **[notes]** Read syntax/semantics and reachability graph
  (Defs. 1.2.1, 1.3.2, 1.3.4, 1.3.9; pp. 12–17); §4.2 incidence matrix,
  marking-equation lemma, sufficient non-reachability and failure of converses
  (Def. 4.2.1, Lemma 4.2.4, Prop. 4.2.8, Remark 4.2.10; pp. 82–85); §4.3.1
  S-invariants (Def. 4.3.1, Prop. 4.3.2, pp. 85–86); §4.4.1 siphons
  (Def. 4.4.1, Prop. 4.4.2, Cor. 4.4.3, Prop. 4.4.4, pp. 90–92); §4.4.2 traps
  (Def. 4.4.7, Prop. 4.4.8, Prop. 4.4.10, pp. 92–93). Used for the marking
  equation limitation, siphons/traps and the deadlock-trap property; lecture
  notes, not peer-reviewed, used to corroborate Heiner et al. and standard
  terminology.
- **Rakow, A. (2011).** *Slicing and Reduction Techniques for Model Checking
  Petri Nets.* PhD dissertation, Carl von Ossietzky Universität Oldenburg.
  `https://d-nb.info/1022124684/34`. **[notes]** Read §2.2 Petri net
  definitions/firing, §2.4 semantics, §2.5 relative/weak/strong fairness
  (Def. 2.5.1, Prop. 2.5.2, pp. 19–21; example Fig. 2.3(a) exhibits a
  weakly fair sequence avoiding an infinitely-often-enabled transition).
  Used for Definition 7 and the weak/strong distinction; no claim that the
  presented W_fair/W_generate examples are new as generic fairness examples.
- **Murata, T. (1989).** *Petri nets: Properties, analysis and applications.*
  Proceedings of the IEEE 77(4):541–580, DOI `10.1109/5.24143`.
  **[abstract/metadata]** PDF copies found were scanned images; no technical
  claim beyond standard taxonomy/background relies on a specific Murata
  theorem. Cited for provenance of the Petri-net framework only.
- **Commoner, F., Holt, A. W., Even, S., & Pnueli, A. (1971).** *Marked
  directed graphs.* Journal of Computer and System Sciences 5(5):511–523,
  DOI `10.1016/S0022-0000(71)80013-2`. **[abstract/metadata]** Original PDF
  not read in full; Commoner's theorem (free-choice liveness iff every siphon
  contains a marked trap) is stated in Heiner et al. 2008 Theorem 1 and
  Esparza 2019 Prop. 4.4.10 (the latter gives the sufficient general
  deadlock-freedom statement). No exact theorem number from the original is
  attributed.
- **Dittrich, P., & Speroni di Fenizio, P. (2007).** *Chemical Organisation
  Theory.* Bulletin of Mathematical Biology 69(4):1199–1231,
  DOI `10.1007/s11538-006-9130-8`; preprint
  `https://users.fmi.uni-jena.de/~dittrich/p/DS2007.pdf`. **[full]** Read
  Def. 1 (algebraic chemistry, p. 4), Def. 3 (closed set, p. 6),
  Def. 6 (semi-self-maintaining, p. 7), Def. 8 (semi-organisation, p. 8),
  Def. 10 (self-maintaining flux vector, pp. 8–9), Def. 13 (organization =
  closed + self-maintaining, p. 11), Lemma 12 (p. 10). Used for the COT
  definition in Definition 5 and the contrast in Prop. 5/C6; COT's ground
  vs generator distinction is cited from its Defs. 11–13 and prior-read
  §4.3.3 only at the level recorded in Round-1 notes.
- **Montévil, M., & Mossio, M. (2015).** *Biological organisation as closure
  of constraints.* Journal of Theoretical Biology 372:179–191,
  DOI `10.1016/j.jtbi.2015.02.029`. **[abstract/metadata; repo]** Preprint
  URL attempted in this session returned HTTP 404; the conceptual
  closure-of-constraints contrast is taken from the Round-1 H note's
  previously recorded reading, not used for a formal theorem here. RCR's
  interaction-extension condition (Prop. 2) is a rule-level analogue of
  closure under constraint maintenance, not an identification with it.
- **Round-2 H1/H2 and Round-1 H notes [repo].** `notes/spontaneous_organization/
  round2/H1_alternative_foundation.md` (Operational Context Sheaf),
  `notes/spontaneous_organization/round2/H2_competing_foundation.md`
  (Current-Supported Maintenance), and `notes/spontaneous_organization/
  programs/H_foundations_team1.md`, `H_foundations_team2.md` (DEW/SROS). Read
  in full before drafting for the contrasts in §6; no definitions or claims
  from them are silently imported. The H1/H2 exact artifacts were not
  re-run; only note statements are quoted as their claims.
- **Web search leads not used for technical claims.** Searches for "Petri net
  self-maintaining organization trap siphon autopoiesis", "chemical
  organization theory Petri net siphon trap", and "weak strong fairness Petri
  net" returned the tutorial/dissertation/book sources above plus
  research/teaching pages; only the read primary/notes sources are used for
  definitions. ETH lecture notes
  (`https://disco.ethz.ch/courses/hs21/des/lectures/PetriNets_withNotes.pdf`)
  were also read in-session and independently state the incidence-matrix
  necessary-but-not-sufficient reachability condition and place-invariant
  definitions; they are not relied on where a peer-reviewed/notes source is
  available.

**Novelty status.** No priority claim is made. Traps, siphons, P-invariants,
the marking equation, reachability graphs, terminal-SCC liveness and weak/
strong fairness are standard Petri-net theory (Murata 1989; Commoner et al.
1971; Heiner et al. 2008; Esparza 2019; Rakow 2011). COT closure and
self-maintenance are Dittrich & Speroni di Fenizio (2007). The candidate
contribution here is the package: (i) the RCR operational profile definitions
for sustained organization with nondegenerate turnover; (ii) the exact
interaction-extension criterion; (iii) the exact minimal oscillator and the
counterexample set separating trap/siphon/invariant/closure/reachability/
fairness/generativity; (iv) the cross-foundation comparison including the
exact H1/H2 disagreement axes. These may overlap with existing Petri-net
modelling of biological organization; no exhaustive literature/priority check
was possible in this session, and no novelty is claimed for the machinery.

## 9. Scope, residual risks and open items

1. **Finite well-mixed rewriting specialization.** Worlds are finite sets of
   places with multiset events; no sites, local neighborhoods, spatial lattice,
   metric or dimension are primitive. Extending to local rewriting and
   comparing geometric versus low-diameter networks is future work and must
   not be treated as spatial geometry without explicit specialization.
2. **Relativity of structural predicates.** Traps, siphons and P-invariants
   depend on the declared events, their multiplicities, and the support \(Q\).
   Adding or removing events changes them (Prop. 2); "irreversible extinction"
   is relative to the fixed rule set (C12). A whole-net trap can be trivial
   (C13), and inert/vacuous traps appear; minimal/proper supports must be used.
3. **Trap sufficiency not necessity; reachability limits.** A marked trap
   guarantees support-level persistence under all schedules, but place-level
   persistence and fixed-marking persistence can hold without a trap
   certificate (`W_latent`). In general, reachability for Petri nets is
   undecidable/tractable only in restricted classes; no general decidability
   claim is made. Two unbounded worlds (`W_common_no_pinv`, `W_add_preserves`)
   are not globally enumerated; only structural facts and finite exact
   prefixes are claimed. State-equation sufficiency fails (`W_state_gap`).
4. **Fairness and typicality.** Weak/strong fairness are quantified per
   declared event set; no canonical scheduler is privileged. The positive
   kernel used for almost-sure statements is an explicit modeling choice, not
   a justified distribution over possible worlds. Finite cycle checks cover
   small graphs; infinite/continuous and partial-order fairness are open.
5. **Not function, agency or selection.** A sustaining witness is turnover and
   self-production of a support, not functional organization,
   differentiation, reproduction or agency. `W_osc` is a minimal oscillator,
   not evidence of rich organization; `W_generate` is a finite calibration
   witness, not spontaneous discovery. `W_noise` shows that event counts
   reward noise; the nondegenerate condition and profile are deliberate
   safeguards, not a scalar solution.
6. **Low diameter is not dimension.** Small SCC/state-graph diameters in
   `W_osc`/`W_fair`/`W_generate` are event-distance diameters, not spatial
   dimension; no geometry or curvature claim is made. The realized causal
   accessibility is directed and non-metrical (`W_die`, `W_generate`,
   `W_seed_gap`).
7. **No Lean/independent audit.** No Lean formalization was produced; the
   verifier is independent of the generator's algorithms but shares the
   operational definitions, so it checks implementation, not modeling choices.
   No external audit loop was run for this H3 note; no external acceptance
   is claimed.
8. **H1/H2 comparison scope.** The comparison uses the Round-2 notes and
   reads H1/OCS and H2/CSM claims as stated there; no formal translation
   between the frameworks is established. The exact disagreements (`W_osc`
   active trap vs CSM zero affinity; OCS gluing obstruction vs RCR empty
   siphon/state equation) are minimal-world observations, not a general
   theorem that one foundation is stronger than another.
9. **Full-text/literature debt.** Murata (1989) scanned PDF unavailable, so
   no specific Murata theorem is attributed; Commoner et al. (1971) original
   not read (statement via Heiner/Esparza); Montévil–Mossio preprint fetch
   failed; some search results are snippets only and are not used for
   technical claims. Novelty/priority relative to existing Petri-net
   organization and autopoiesis literature remains unverified.
10. **No physical lift.** No relativity, quantum, gravity, physical curvature,
    agency or evolutionary-selection claim is made. Any such lift would
    require explicit additional axioms; RCR is a finite operational
    mathematical foundation only.

## 10. Next objectives

1. **Probabilistic and asymptotic lift.** Declare Markov rates on RCR worlds
   and compare trap/siphon support constraints with absorption probabilities,
   quasi-stationary behaviour and H2's current/committor verdicts; test the
   exact `W_osc` disagreement and whether reservoir weights give bounds on
   extinction times. Do not import a canonical distribution over worlds.
2. **Locality and geometry comparison.** Add declared local interaction
   neighborhoods to RCR and compare geometric vs low-diameter fabrics under
   matched resource budgets, preserving the distinction between rule
   incidence, structural cores, realized reachability and observer readout.
3. **Functional differentiation.** Enrich supports with interfaces/roles and
   test whether a minimal trap can be functionally differentiated without
   collapsing back into a static closure or a single activity scalar;
   compare COT's functional differentiation and Montévil–Mossio closure.
4. **Cross-formalism protocol.** Run shared exact worlds through H1/OCS,
   H2/CSM and RCR adapters; preserve disagreements (e.g. `W_osc` vs CSM,
   `W_seed_gap` vs OCS obstruction, `W_state_gap` vs both) as counterexample
   records rather than averaging into one score.
5. **Lean and independent audit.** Formalize trap/siphon invariance, P-invariant
   support implication, extension criterion, state-equation gap and
   non-nested minimal traps; keep exact enumeration as external check and
   preserve attempts/failures.
6. **Infinite and growing worlds.** Extend trap/siphon/P-invariant analysis to
   infinite or parameterized families with declared finiteness/regularity
   conditions; distinguish finite recurrence from unbounded growth and
   asymptotic maintenance.

---

### Appendix A. Exact artifact map and headline counts

- 18 worlds in `data/rcr_exact_results.json`: `W_static`, `W_noise`,
  `W_vanish`, `W_die`, `W_osc`, `W_seed_gap`, `W_fair`, `W_latent`,
  `W_state_gap`, `W_common_no_pinv`, `W_add_preserves`, `W_add_destroys`,
  `W_product_closed_not_trap`, `W_trap_not_siphon`, `W_siph_not_trap`,
  `W_generate`, `W_trap_intersection`, `W_siphon_intersection`.
- Minimal single-token enumeration: 24 labeled worlds in the declared class,
  2 active marking-changing worlds (the two relabelings of `a<->b`).
- Exact reachable state counts for finite worlds: `W_static` 1, `W_noise` 1,
  `W_vanish` 2, `W_die` 2, `W_osc` 2, `W_seed_gap` 1, `W_fair` 3,
  `W_latent` 1, `W_state_gap` 1, `W_add_destroys` 3,
  `W_product_closed_not_trap` 3, `W_trap_not_siphon` 5, `W_siph_not_trap` 3,
  `W_generate` 7, `W_trap_intersection` 2, `W_siphon_intersection` 1.
  `W_common_no_pinv` and `W_add_preserves` are unbounded and not enumerated.
- Exact fairness/terminal facts: `W_osc` terminal SCC of 2 states; `W_fair`
  terminal SCC of 3 states; `W_generate` terminal SCC of 4 states; `W_fair`
  weak cycle avoiding `r3` (`r1,r2`), strong-fair forcing by cycle check;
  `W_generate` weak cycle avoiding `g` (`r1,r2` from `a=2`), strong-fair and
  positive-kernel forcing.
- Verification: `run_rcr.py` deterministic; `verify_rcr.py` 609 exact checks
  across 18 worlds; pytest 19 passed. No staged files; no prior artifact
  content modified.
