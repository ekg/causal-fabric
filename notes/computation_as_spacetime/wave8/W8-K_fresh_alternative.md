# W8-K — Fresh independent alternative: catalytic production fabrics (CPF)

*Wave 8, lane W8-K. Independent derivation from `DIRECTION.md` and foundational
program statements before reading Wave-6/7 synthesis or the prevailing
carrier/fiber schema. Comparison to the prevailing schema and W8-A is recorded
only in §5, after the independent formulation and results in §§1–4 were fixed.*

*Audit revision (Wave-8 audit-fix pass): §5.6 is marked stale as originally written and now includes an actual comparison to the completed W8-A note; Theorem 4(4)'s latent-spectator example now states the base-organization qualifier for `{a,z}`. Theorems 1–5 are unchanged (no mathematical error found in them by the adversarial review). See `W8_AUDIT_FIXES.md`.*

---

## 0. Orientation record (per `AGENTS.md`, citing `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** What must a causal fabric possess
   for coherent, extended, *sustained generative* organization to exist:
   distinctions maintained through interventions, transformations continuing,
   new organization arising without annihilation, with no global clock, no
   supplied lattice/metric/state slice, and no primitive separation between
   observer and fabric? Conversely, which structures are forced by observable
   intervention behavior and which are contingent on an implementation?
2. **Alternative explanations and assumptions held open.** The independent
   formulation below takes *production dependencies among distinctions* rather
   than states, events, carriers, or realization fibers as primitive. It is
   deliberately compared against event/Petri-net, autocatalytic-set,
   chemical-organization, and closure-system readings. Assumptions named
   explicitly: finite type set (except one infinite boundary example); set-level
   presence/absence (no multiplicities, concentrations, rates, or timing);
   non-consuming (catalytic) reaction firing inside a saturation run; a declared
   intervention semantics (retain a seed subset, run all enabled production to
   saturation). No primitive global clock, foliation, spatial lattice, graph
   topology, observer frame, physical substrate, or quantum-gravity/curvature
   claim is installed. Distinguish viability from evolutionary selection;
   distinguish event existence from observer accessibility.
3. **What would count as advance, boundary, or failure for this lane.**
   *Advance*: an exact theorem/counterexample that changes what the next cycle
   can say about necessary organization or sustained generativity — in
   particular, an exact separation between behavior-level fiber data and
   renewal/generation/construction structure, or a non-vacuous finite model
   with an exact obstruction. *Boundary*: an exact obstruction naming the
   dropped hypothesis (finiteness, monotonicity, source-free reactions,
   behavioral resolution). *Failure*: presenting the framework, number of
   checks, or a renaming of standard chemical-organization vocabulary as
   progress; claiming a supplied semantics is emergent.
4. **Avoiding proxy progress.** The load-bearing questions here are: does the
   formulation exclude a substantial class of worlds (e.g. finite acyclic
   source-free fabrics cannot sustain any nonempty organization), does it
   identify a necessary structure (a production cycle in finite fabrics), and
   does it expose a sharp limit of behavior-level realization fibers (yes:
   renewal, organizations, and direct construction structure are not functions
   of closure behavior). Theorem/test counts are reported only as evidence, not
   as progress.
5. **Unresolved questions and possible redirection.** This lane does not read
   the Wave-7 open list before deriving; after §5 it records which Wave-7/W8
   questions the formulation touches (realization fiber, constructional
   dependence, minimum bases, spectator hardening, organized generativity,
   finite/infinite boundary). Redirection offered: if adopted, the next object
   should be a *production/construction hypergraph plus an explicit loss or
   intervention model*, not a fiber over behavior; closure behavior alone
   underdetermines renewal and direct construction.

### Independence protocol actually followed

- Read `DIRECTION.md`, `COMPUTATION_AS_SPACETIME_PROGRAM.md`,
  `notes/computation_as_spacetime/orientation.md`, and `WAVE8_BRIEF.md`.
- Did **not** read `notes/computation_as_spacetime/wave6/` or `wave7/`, any
  `SYNTHESIS_WAVE*`, `STATUS_WAVE*`, `FINAL_VERIFICATION_WAVE*`, or the living
  manuscript before fixing §§1–4.
- Primary literature was consulted for the neighboring formalisms named in §1.3
  (chemical organization theory, RAF sets, Fontana–Buss organization) before
  writing §§1–4; that literature is prior art, not Wave-6/7 synthesis.
- Only after §§1–4 were written did §5 consult the prevailing schema and any
  available W8-A output.

---

## 1. Independent formulation: catalytic production fabrics

### 1.1 Why start from production dependencies rather than a realization fiber

`DIRECTION.md` begins with distinctions, transformations, dependence, and
composition, and insists that a structure that persists by doing nothing is not
yet the target phenomenon. Chemical organization theory and autocatalytic-set
theory supply a neighboring exact language: a world can be represented by a set
of *distinction types* and *production rules* saying that certain types can
produce others. This makes three notions independently meaningful without any
global clock:

- *what can be reached from a supplied set* (closure / behavior under
  interventions),
- *whether every distinction in a set has an internal producer*
  (self-production / renewal),
- *whether a closed self-producing set can produce anything beyond itself*
  (generative expansion).

The formulation is deliberately *not* introduced as a carrier/fiber schema: the
primary object is the production fabric itself; behavior is a derived quotient;
the fiber over a behavior is a set of fabrics, not a foundational entity.

### 1.2 Definitions

A **catalytic production fabric** (CPF) is a pair \(F=(X,R)\) where:

- \(X\) is a finite set of **distinction types** (a set, not a multiset; no
  multiplicity, concentration, or rate is represented);
- \(R\) is a finite set of **reactions** \(r=(A\to B)\) with \(A,B\subseteq X\).
  A reaction is *source-free* (endogenous) if \(A\ne\varnothing\); \(A=\varnothing\)
  is an **input/source** reaction; \(B=\varnothing\) is an **output/decay**
  reaction.

**Firing / event reading.** A reaction \(A\to B\) is *enabled* at a current set
\(U\subseteq X\) when \(A\subseteq U\); firing adds \(B\) (no element is removed
during a saturation run). Events are therefore monotone and persistent; causal
order is the ancestry relation "a reaction produced a type consumed by a later
reaction"; there is no global clock and no supplied event order. In the
non-consuming reading, distinct enabled reactions commute.

**Intervention behavior.** An observer who can knock out types and supply a seed
\(S\subseteq X\) retains \(S\) and lets enabled production run to saturation. The
observable outcome is

\[
\mathrm{cl}_F(S) := \bigcap\{T\supseteq S : T \text{ is closed under } R\},
\]

where \(T\) is closed when \(A\subseteq T\) and \((A\to B)\in R\) imply
\(B\subseteq T\). Equivalently \(\mathrm{cl}_F(S)\) is the least fixed point of
\(U\mapsto U\cup\bigcup\{B: (A\to B)\in R,\ A\subseteq U\}\). The **behavior**
of \(F\) is the full closure operator \(\mathrm{cl}_F:2^X\to 2^X\) (equivalently
its table on all subsets). The **realization fiber** of a behavior \(c\) is
\(\{F:\mathrm{cl}_F=c\}\). We do not assume a fiber exists; it is derived and
computed.

**Interactive closure.** \(\mathrm{cl}^{+}_F(S)\) is defined identically but
using only non-source reactions (\(A\ne\varnothing\)). It models what can be
produced *through an existing distinction*; source reactions are excluded.

**Closed, self-producing, organization.**

- \(S\subseteq X\) is **closed** iff \(\mathrm{cl}_F(S)=S\).
- \(S\subseteq X\) is **self-producing** iff for every \(x\in S\) there is
  \((A\to B)\in R\) with \(A\ne\varnothing\), \(A\subseteq S\), and \(x\in B\).
  (Each distinction has an internal producer; persistence-by-doing-nothing with
  no producer does not count.)
- \(S\) is an **organization** iff \(S\ne\varnothing\), \(S\) is closed and
  self-producing.

**Interactional generativity.** \(F\) is **interactionally generative** iff
there is a nonempty self-producing \(S\subseteq X\) with
\(\mathrm{cl}^{+}_F(S)\supsetneq S\). (A self-producing seed expands, using only
non-source reactions, to a strictly larger set; in a source-free fabric
\(\mathrm{cl}^{+}=\mathrm{cl}\).)

**Spectator extension.** \(G\) is a *disjoint spectator extension* of \(F\) if
\(X_G=X\sqcup Z\) with \(Z\ne\varnothing\), every reaction of \(G\) either lies
in \(R\), lies entirely in \(Z\) (both reactants and products subsets of \(Z\),
possibly source reactions), and no reaction mixes \(X\) and \(Z\).

**Minimal construction basis (relative to a declared reaction universe).** For a
behavior \(c\) and a declared set \(\mathcal U\) of allowed reactions, a
constructor set \(R\subseteq\mathcal U\) is a **minimal basis** of \(c\) iff
(i) \(\mathrm{cl}_{(X,R)}=c\), and (ii) no proper subset of \(R\) has behavior
\(c\). Minimality is inclusion-minimal within \(\mathcal U\); it need not be
minimum-cardinality.

### 1.3 Literature placement and distinctions

The definitions are a set-level simplification of existing formal frameworks, not
a new general theory:

- Dittrich & Speroni di Fenizio (2007) define an **algebraic chemistry**
  \(\langle M,R\rangle\) with multiset reactions (Def. 1, PDF p.4), **closed**
  sets and the closure operator \(G_{\mathrm{CL}}\) (Defs. 3–4, PDF p.6),
  **semi-self-maintaining** sets (Def. 6, PDF p.7), **self-maintaining** via a
  positive stoichiometric flux vector (Def. 10, PDF p.8), and **organizations**
  as closed and self-maintaining sets (Def. 13, PDF p.11). In their *catalytic
  flow* special case (all species decay; no non-decay consumption), they prove
  every semi-self-maintaining set is self-maintaining (Lemma 27, PDF p.15), so
  organization coincides with "closed and every molecule has an internal
  producer." Our set-level organization is that catalytic-flow special case
  with multiplicities and decay rates suppressed. We do **not** claim
  Dittrich's general flux self-maintenance reduces to our notion; §1.5 records
  the difference.
- Hordijk (2023) gives a concise formal definition of a chemical reaction system
  and the closure \(\mathrm{cl}_{R'}(X')\) (p.2), and of reflexively
  autocatalytic, food-generated (RAF) sets (p.2–3), with a unique maximal RAF
  (p.4) and subRAF/iRAF partial order (p.4–5), building on Hordijk & Steel
  (2004). Our self-producing condition is a producer condition without the RAF
  catalysis-and-food apparatus and without an external food set; it is weaker
  than RAF in some respects and omits the catalyst relation.
- Fontana & Buss (1994) introduced the minimal notion of "organization" as a
  dynamically maintained algebraic structure (p.759), distinguished
  self-maintenance from reproduction (p.759), and reported "seeding sets"
  sufficient to recreate an organization (p.759). Our self-producing seeds
  saturating to an organization are a set-level analogue of their seeding sets;
  our minimal construction bases (Theorem 5) are a distinct notion (minimal
  reaction subsets generating a behavior).

### 1.4 What this formulation changes relative to a state/fiber picture

- Time is not supplied: the only order is causal ancestry in production; the
  saturation outcome is schedule-independent (Proposition 1).
- "Persistence" splits into at least three notions: a *closed* set (no escape),
  a *self-producing* set (every distinction renewed), and an *organization*
  (both). A behavior table alone does not determine self-production or the
  existence/identity of organizations (Theorem 1).
- "Generativity" is not assumed; it is a strict-expansion predicate. In a
  monotone fixed-type fabric it is severely bounded and cannot coexist with
  closedness (Theorem 3).
- Constructional structure is explicit (the direct reactions), and it is not
  recoverable from behavior or organizations (Theorem 5).

### 1.5 Explicit limitations of the CPF model

- **No stoichiometry/consumption in runs.** A reaction never removes a type
  during saturation. Dittrich et al. model mass balance with multiset
  stoichiometry and positive flux vectors; our set semantics is their
  catalytic-flow special case, not their general theory. In particular, our
  organizations are not their flux self-maintaining organizations when decay
  or non-catalytic consumption is present. Decay reactions \(x\to\varnothing\)
  are included in some witnesses only to mark loss-exposure; our closure treats
  them as producing nothing.
- **No conflicts/resources.** Enabled reactions never compete; asynchronous
  firing is confluent. Consumption, competition, and repair-under-damage require
  a non-monotone extension (Petri net/vector addition system), not claimed here.
- **No rates/timing.** Behavior is qualitative saturation, not transient
  response; no duration, frequency, or operational distance.
- **Intervention semantics is chosen, not derived.** Supply/knockout to
  saturation is one natural observer capability. Other observers (who can
  disable individual reactions, stop early, or observe firing order) may see
  more; Theorem 1 is a boundary for *this* declared behavior, not for all
  conceivable observations. We state this explicitly so no impossibility is
  overgeneralized.
- **No novelty claim.** The closure/organization vocabulary is established in
  the cited literature. The contribution of this lane is an independent
  formulation, exact finite boundary results, and a comparison to the
  carrier/fiber and constructional-dependence programs.

---

## 2. Exact results

All results below are exact in the CPF definitions of §1.2. Finite claims were
also checked by the deterministic stdlib lab in
`experiments/computation_as_spacetime/wave8/W8_K_fresh_alternative/`; exact
commands and outputs are in §7.

### Proposition 1 (Closure operator, schedule independence, saturation bound)

Let \(F=(X,R)\) be a CPF and \(S\subseteq X\).

1. \(\mathrm{cl}_F\) is extensive (\(S\subseteq\mathrm{cl}_F(S)\)), monotone
   (\(S\subseteq T\Rightarrow\mathrm{cl}_F(S)\subseteq\mathrm{cl}_F(T)\)), and
   idempotent (\(\mathrm{cl}_F(\mathrm{cl}_F(S))=\mathrm{cl}_F(S)\)), and
   \(\mathrm{cl}_F(S)\) is the intersection of all closed supersets of \(S\).
2. Any fair asynchronous sequence of enabled reaction firings from \(S\) — one
   that never stops while some enabled reaction would add a new type — reaches
   \(\mathrm{cl}_F(S)\). Order of firing does not affect the terminal set.
3. At most \(|X|\) parallel saturation rounds are needed to reach
   \(\mathrm{cl}_F(S)\); in particular every monotone closure expansion from a
   seed is bounded by \(|X|\) newly added distinction types.

**Proof.** (1) Standard closure-operator facts; the intersection of closed sets
is closed, so the least closed superset exists and equals the intersection
(Dittrich & Speroni di Fenizio 2007, Def. 4 and p.6 proof). (2) Every reachable
set is contained in \(\mathrm{cl}_F(S)\): by induction on firings, a reaction
enabled at \(U\subseteq\mathrm{cl}_F(S)\) has \(A\subseteq\mathrm{cl}_F(S)\),
hence \(B\subseteq\mathrm{cl}_F(S)\) because \(\mathrm{cl}_F(S)\) is closed.
Let \(T\) be the terminal set of a fair run. Then \(T\subseteq\mathrm{cl}_F(S)\),
\(T\supseteq S\), and no reaction enabled at \(T\) adds anything outside \(T\);
so \(T\) is closed, hence \(\mathrm{cl}_F(S)\subseteq T\). Thus \(T=\mathrm{cl}_F(S)\).
(3) Define parallel stages \(C_0=S\),
\(C_{k+1}=C_k\cup\bigcup\{B:(A\to B)\in R,\ A\subseteq C_k\}\). If
\(C_{k+1}\ne C_k\), at least one new type is added; since \(|X|\) is finite,
the sequence stabilizes in at most \(|X|\) strict rounds. \(\square\)

The lab independently verified saturation-round bounds and checked all 16,384
(fabric, seed) pairs for unique terminal saturation (see §7; maximum observed
rounds = 1 on that universe).

### Theorem 1 (Behavioral fiber does not determine renewal)

Let \(F=(X,R)\) be any CPF and let \(L\subseteq X\). Let \(F^{+L}\) be obtained by
adding the self-loop reactions \(\{x\to x : x\in L\}\). Then:

1. \(\mathrm{cl}_{F^{+L}}=\mathrm{cl}_F\) on every subset of \(X\); adding or
   removing self-loops is invisible to closure behavior.
2. Nevertheless self-producing sets and organizations can differ. In the
   minimal case \(X=\{a\}\),
   \[
   F_0=(\{a\},\{a\to\varnothing\}),\qquad
   F_1=(\{a\},\{a\to a,\ a\to\varnothing\}),
   \]
   have the same behavior \(\mathrm{cl}(S)=S\) for \(S=\varnothing,\{a\}\), but
   \(F_0\) has no nonempty organization while \(\{a\}\) is an organization in
   \(F_1\).
3. Consequently, the fiber of a closure behavior can contain both fabrics with
   no self-renewing organization and fabrics with one; “persistence by doing
   nothing” and “active renewal” are not separated by the closure behavior.

**Proof.** (1) For any \(U\subseteq X\), a loop \(x\to x\) adds \(x\) only when
\(x\in U\), so it never changes one-step production; hence it does not change
the least fixed point. (2) Direct computation: \(a\to\varnothing\) produces
\(\varnothing\subseteq U\) for \(U=\{a\}\), so \(\mathrm{cl}=\) identity in both;
in \(F_0\) the only reaction produces no member of \(\{a\}\), so \(\{a\}\) is not
self-producing; in \(F_1\), \(a\to a\) produces \(a\) from \(\{a\}\), so
\(\{a\}\) is closed and self-producing. (3) Follows. \(\square\)

**Bounded exhaustive evidence (n=2).** Over the universe of all \(2^{12}=4096\)
source-free fabrics on \(X=\{a,b\}\) (nonempty reactants, arbitrary product
subset), there are exactly **4** distinct closure behaviors and fibers have
sizes \(256,768,768,2304\); **3 of the 4** behaviors have a fiber containing
both fabrics with differing nonempty-organization sets. This is a bounded
exhaustive fact, not an all-parameter claim.

**Consequence for a fiber program.** Any claimed necessary structure across the
realization fiber of a behavior must be invariant under self-loop decoration.
Renewal-related properties are therefore not recoverable from the fiber over
closure behavior; a second, intensional relation must supply them (see §5).

**Source-masking observation (interactive closure is not determined by full
closure when sources exist).** Let \(X=\{a,b\}\),
\(F_1=(X,\{\varnothing\to b\})\) and
\(F_2=(X,\{\varnothing\to b,\ a\to b\})\). Both have the same full closure
operator: \(\mathrm{cl}(\varnothing)=\{b\}\),
\(\mathrm{cl}(\{a\})=\{a,b\}\), \(\mathrm{cl}(\{b\})=\{b\}\),
\(\mathrm{cl}(\{a,b\})=\{a,b\}\); and both have no nonempty organization
(the source \(\varnothing\to b\) is excluded from self-production). But the
interactive closures differ: \(\mathrm{cl}^{+}_{F_1}(\{a\})=\{a\}\) while
\(\mathrm{cl}^{+}_{F_2}(\{a\})=\{a,b\}\). A source reaction can hide a
direct non-source reaction from full closure behavior. The lab checks this
pair (`source_masked_F1`, `source_masked_F2`). In source-free fabrics
\(\mathrm{cl}^{+}=\mathrm{cl}\); with sources, interactive closure and direct
construction need extra non-source structure.

### Theorem 2 (Finite cycle necessity; sharpness and infinite boundary)

Let \(F=(X,R)\) be source-free (every reactant set is nonempty), and define the
**type dependency digraph** \(D_F\) with vertex set \(X\) and an edge
\(x\to y\) whenever some \((A\to B)\in R\) has \(x\in A\) and \(y\in B\).

1. **(Finite necessity).** If \(X\) is finite and \(S\subseteq X\) is nonempty and
   self-producing, then \(D_F\) contains a directed cycle.
   Equivalently: if \(D_F\) is acyclic, \(F\) has no nonempty organization.
2. **(Cycle is not sufficient).** \(X=\{a,b\}\),
   \(R=\{a+b\to a,\ b\to\varnothing\}\) has a directed cycle \(a\to a\) in
   \(D_F\), yet has no nonempty organization.
3. **(Finiteness is essential — infinite acyclic counterexample).** Let
   \(X=\mathbb N\) and \(R=\{\{n+1\}\to\{n\}: n\in\mathbb N\}\). \(D_F\) has
   edges \(n+1\to n\) and is acyclic (no directed cycles). Nevertheless
   \(X=\mathbb N\) is closed and self-producing, hence an organization. Every
   finite initial segment \(\{0,\dots,N\}\) is closed but not self-producing
   (type \(N\) has no producer inside the segment), and by part 1 no finite
   induced subfabric has a nonempty organization.

**Proof.** (1) Pick \(x_0\in S\). Since \(S\) is self-producing, choose a
reaction \(A_0\to B_0\in R\) with \(A_0\subseteq S\), \(A_0\ne\varnothing\), and
\(x_0\in B_0\). Choose \(x_1\in A_0\subseteq S\). Repeating yields a sequence
\(x_0,x_1,x_2,\dots\) in finite \(S\) with edges \(x_{i+1}\to x_i\) in \(D_F\).
Some \(x_i=x_j\) with \(i<j\), giving a directed cycle
\(x_j\to x_{j-1}\to\cdots\to x_i=x_j\). (2) Direct check: the only reaction
with reactants inside \(\{a\}\) or \(\{b\}\) cannot produce \(a\) and \(b\)
respectively; for \(\{a\}\) no enabled reaction produces \(a\) (since
\(a+b\to a\) needs \(b\)), for \(\{b\}\) no enabled reaction produces \(b\)
(since \(b\to\varnothing\) produces only \(\varnothing\)), and for \(\{a,b\}\)
\(b\) has no producer at all. (3) For each \(n\),
\(\{n+1\}\to\{n\}\) has nonempty reactants and produces \(n\); \(X\) is
trivially closed and self-producing. \(D_F\) has no directed cycle because
natural-number edges strictly decrease. In \(\{0,\dots,N\}\), no reaction
produces \(N\), so no nonempty subset can be self-producing. \(\square\)

**Bounded exhaustive evidence (n=2).** Across all 4096 source-free fabrics on
\(\{a,b\}\): **0** fabrics with acyclic \(D_F\) have a nonempty organization
(necessity verified in the bounded universe), and **32** fabrics have a cyclic
\(D_F\) but no nonempty organization (sharpness non-vacuously realized).
The infinite example is a proof, not machine-verified.

**Interpretation.** In a finite, source-free fabric, sustained nonempty
organization requires a closed dependency cycle (autocatalytic feedback, in
the broad sense of Dittrich & Speroni di Fenizio 2007, p.7). The converse can
fail because a cycle edge may belong to a reaction whose other reactants are
never produced; a graph cycle is only a necessary condition. Finiteness is
essential: an unbounded descending producer chain supports self-production with
no cycle, but no finite fragment of it is an organization. This is a clean
finite-certificate/asymptotic boundary relevant to the program's distinction
between existence in the complete fabric and finite accessibility.

### Theorem 3 (Absorption: sustained closure and generative expansion are incompatible in monotone fixed-type fabrics)

Let \(F=(X,R)\) be a CPF and \(S\subseteq X\).

1. If \(S\) is closed, then every \(T\) generated from \(S\)
   (\(T\subseteq\mathrm{cl}_F(S)\)) satisfies \(T\subseteq S\). Hence a closed
   organization cannot generate a strictly larger organization within the same
   fixed type set \(X\) by monotone production.
2. If \(S\ne\varnothing\) is self-producing and \(F\) is source-free, then
   \(\mathrm{cl}_F(S)\) is an organization (it is closed by definition, and
   every element added during saturation has an internal producer at the stage
   it appears). Thus in source-free fabrics, nonempty self-producing seeds
   always saturate to organizations, and interactional generativity is exactly
   the existence of a nonempty self-producing non-closed seed \(S\) with
   \(\mathrm{cl}^{+}_F(S)\supsetneq S\).
3. In a finite fabric, every closure expansion adds at most \(|X|\) types and
   saturates in at most \(|X|\) parallel rounds (Proposition 1(3)). Therefore no
   monotone CPF on a fixed finite type set can sustain open-ended generative
   accumulation: every seed reaches its organization and then stops.
4. The expansion notion is nevertheless non-vacuous. In
   \[
   F_{\mathrm{exp}}=(\{a,b\},\{a\to a,\ a\to b\}),
   \]
   \(\{a\}\) is self-producing but not closed, \(\{a,b\}\) is the unique
   nonempty organization, and \(\mathrm{cl}_F(\{a\})=\{a,b\}\). So
   \(F_{\mathrm{exp}}\) is interactionally generative.

**Proof.** (1) \(\mathrm{cl}_F(S)=S\), so \(T\subseteq\mathrm{cl}_F(S)=S\).
(2) Closedness of \(\mathrm{cl}_F(S)\) holds by construction; nonemptiness is
assumed. For
\(y\in\mathrm{cl}_F(S)\setminus S\), let \(C_k\) be the first parallel stage at
which \(y\) appears; then some reaction \(A\to B\) has \(A\subseteq C_{k-1}\) and
\(y\in B\). Since \(F\) is source-free, \(A\ne\varnothing\); since
\(C_{k-1}\subseteq\mathrm{cl}_F(S)\), \(y\) has a producer within
\(\mathrm{cl}_F(S)\). Elements of \(S\) have internal producers by
self-production. (3) From Proposition 1(3) and the definition. (4) Direct
check: \(a\to a\) makes \(\{a\}\) self-producing; \(a\to b\) produces \(b\)
outside \(\{a\}\), so \(\{a\}\) is not closed; \(\{a,b\}\) is closed and
self-producing; \(\{b\}\) is closed but not self-producing. \(\square\)

**Consequence.** The central phenomenon named in `DIRECTION.md` — *sustained,
generative organization* — cannot be represented by a single monotone CPF on a
fixed finite type set: “sustained” (closed + self-producing) and “generative”
(strict expansion) pull apart. To model their coexistence one must add at least
one of: (i) an open/unbounded type universe (new distinctions not in a fixed
finite \(X\)), (ii) non-monotone loss/consumption (so an organization can lose
and replace distinctions, or restructure while remaining self-producing), or
(iii) a meta-level construction operation whose output is a new fabric rather
than a subset of the same \(X\). This is a boundary result for the alternative
formulation, not a refutation of the program's aim.

### Theorem 4 (Spectator/source invariance, up to separable spectator witnesses)

Let \(G\) be a disjoint spectator extension of \(F=(X,R)\) by \(Z\) (§1.2). Then:

1. For every \(S\subseteq X\),
   \(\mathrm{cl}^{+}_G(S)=\mathrm{cl}^{+}_F(S)\). No spectator or source
   reaction in \(Z\) can be triggered from a seed in \(X\) because there are no
   mixing reactions and source reactions are ignored by \(\mathrm{cl}^{+}\).
2. For \(S=S_X\cup S_Z\) with \(S_X\subseteq X\) and \(S_Z\subseteq Z\),
   \(\mathrm{cl}^{+}_G(S)=\mathrm{cl}^{+}_F(S_X)\cup\mathrm{cl}^{+}_{G|Z}(S_Z)\),
   and \(S\) is self-producing in \(G\) iff \(S_X\) is self-producing in
   \(F\) (or empty) and \(S_Z\) is self-producing in the spectator component
   \(G|Z\) (or empty).
3. Therefore \(G\) is interactionally generative iff \(F\) is interactionally
   generative **or** the spectator component \(G|Z\) is interactionally
   generative. Any new witness supported only on \(Z\) is separable/
   independent; witnesses generated from seeds in \(X\) are exactly those of
   \(F\), unchanged. In particular, *\(X\)-relative* interactional generativity
   (witness seed \(S\subseteq X\)) is invariant under every disjoint spectator
   extension.
4. A noise-source spectator \((\{z\},\{\varnothing\to z,\ z\to z\})\) can create
   the organization \(\{z\}\) from \(\varnothing\) under full closure:
   \(\mathrm{cl}_G(\varnothing)=\{z\}\); but
   \(\mathrm{cl}^{+}_G(\varnothing)=\varnothing\), and no interactional
   generativity witness is added (the component \(z\to z\) has no strict
   expansion). A latent spectator \((\{z\},\{z\to z\})\) changes full behavior
   on old subsets not at all and adds only organizations supported on seeds
   containing \(z\) (e.g. \(\{z\}\), and \(\{a,z\}\) **only if the base
   already has \(\{a\}\) as an organization**, as in the lab's
   `F_1=(a\to a,\ a\to\varnothing)`; for the base
   `F_0=(a\to\varnothing)`, which has no organization, \(\{a,z\}\) is not
   self-producing); it creates no expansion
   witness from \(X\) and is itself non-generative.
5. Consequently, for disjoint extensions whose spectator component is itself
   not interactionally generative (including latent and noise-source
   spectators), the global interactional-generativity predicate is unchanged.
   Any global change can only come from an independent, separable witness
   entirely in \(Z\), which a non-separability/factorization clause must
   exclude.

**Proof.** (1) Induct on saturation stages using only non-source reactions with
reactants in the current set, which starts in \(X\). A reaction in \(Z\) cannot
have nonempty reactants in \(X\) (no mixing), and source reactions are skipped;
reactions in \(R\) cannot add elements of \(Z\). (2) Reactions have no mixing
layer, so interactive closure decomposes. Self-production of \(x\in S_X\)
requires a nonempty reactant set \(A\subseteq S\) and a product containing \(x\);
no \(Z\)-reaction has a product in \(X\) and no \(R\)-reaction has a reactant in
\(Z\), so \(A\subseteq S_X\) and the producer lies in \(R\); symmetrically for
\(z\in S_Z\), using \(G|Z\). (3) From (2): strict interactive expansion in
\(G\) is strict expansion in one of the two independent components. (4) Direct
computation; the noise source makes \(z\) appear from \(\varnothing\) under full
closure, but \(\mathrm{cl}^{+}\) skips it and from \(\{z\}\) the self-loop only
returns \(\{z\}\). (5) From (1)–(4). \(\square\)

**Non-vacuous taxonomy witnesses (all lab-checked).**

| Fabric | Behavior \(\mathrm{cl}\) | Self-producing sets | Organizations | Interactionally generative | \(D_F\) acyclic |
|---|---|---|---|---|---|
| \(F_0=(\{a\},\{a\to\varnothing\})\) | identity | \(\varnothing\) | none | no | yes |
| \(F_1=(\{a\},\{a\to a,a\to\varnothing\})\) | identity | \(\{a\}\) | \(\{a\}\) | no | no |
| \(F_{\mathrm{exp}}=(\{a,b\},\{a\to a,a\to b\})\) | \(\{a\}\mapsto\{a,b\}\), \(\{b\}\mapsto\{b\}\) | \(\{a\},\{a,b\}\) | \(\{a,b\}\) | yes | no |
| acyclic no-org \((\{a,b\},\{a\to b,b\to\varnothing\})\) | chain | \(\varnothing\) | none | no | yes |
| cycle-but-no-org \((\{a,b\},\{a+b\to a,b\to\varnothing\})\) | identity | \(\varnothing\) | none | no | no |

\(F_0\) and \(F_1\) have the same behavior but differ on renewal/organization;
\(F_1\) is sustained without being generative; \(F_{\mathrm{exp}}\) expands from
a non-closed self-producing seed to an organization; the last two show the
cycle condition is not sufficient.

### Theorem 5 (Direct construction structure is not identifiable from behavior or organizations; minimal bases are non-unique and non-isomorphic)

1. **(n=3, behavior and organizations fixed, direct relation differs.)**
   Let \(X=\{a,b,c\}\). Let
   \(F_{\triangle}\) have \(R_{\triangle}=\{a\to b,\ b\to c,\ c\to a\}\) (3
   reactions), and let \(F_{\boxtimes}\) have all six reactions \(x\to y\) for
   \(x\ne y\) (6 reactions). Then:
   - both have the same closure behavior: \(\mathrm{cl}(\varnothing)=\varnothing\)
     and \(\mathrm{cl}(S)=X\) for every nonempty \(S\);
   - both have the same closed sets \(\{\varnothing,X\}\) and the same unique
     nonempty organization \(\{X\}\);
   - their direct reaction relations differ (3 vs 6; \(F_{\boxtimes}\) has
     proper self-producing pairs such as \(\{a,b\}\) since \(a\leftrightarrow b\),
     while \(F_{\triangle}\) has no proper nonempty self-producing subset).
   Thus closure behavior and organizations do not determine the direct
   construction relation, even up to number of reactions.
2. **(n=4, irredundant minimal bases non-unique, non-isomorphic, different
   cardinality.)** Declare the reaction universe
   \(\mathcal U=\{x\to y: x,y\in\{a,b,c,d\},x\ne y\}\). Both
   \[
   R_4=\{a\to b,\ b\to c,\ c\to d,\ d\to a\}
   \]
   and
   \[
   R_{2+3}=\{a\to b,\ b\to a,\ a\to c,\ c\to d,\ d\to a\}
   \]
   are inclusion-minimal bases of the behavior
   \(\mathrm{cl}(S)=X\) for all nonempty \(S\), \(\mathrm{cl}(\varnothing)=\varnothing\).
   They have the same behavior and the same unique nonempty organization
   \(\{X\}\), but \(|R_4|=4\ne5=|R_{2+3}|\) and the digraphs are non-isomorphic
   (a single directed 4-cycle vs two directed cycles sharing vertex \(a\)).
3. **(Bounded exhaustive count on \(\mathcal U\).)** Among all \(2^{12}=4096\)
   reaction subsets of \(\mathcal U\), **1606** realize the behavior
   \(\mathrm{cl}(S)=X\) for nonempty \(S\); **58** are inclusion-minimal bases,
   with cardinality distribution \(6\) of size 4, \(36\) of size 5, and \(16\)
   of size 6. Both \(R_4\) and \(R_{2+3}\) are among the 58. This is a bounded
   scan of one 12-reaction universe; it is not an all-\(n\) classification.
4. **(Consequence.)** If a constructional-dependence relation \(C\) is to be
   read off observable behavior (or even off saturation organizations), it is
   underdetermined: multiple non-isomorphic minimal direct-construction bases
   generate the same behavior and the same organizations. If \(C\) is instead
   defined as a minimal basis, it is not unique; a further selection
   rule/quotient is required. This is an exact counterexample to any claim that
   constructional structure is *forced* by behavior/organization semantics in
   this formulation.

**Proof.** (1)–(2) Direct verification of closure and self-production; noted in
§7 lab outputs (`cycle3`, `complete3`, `cycle4`, `two_cycles4`). For (2),
minimality: removing any edge from \(R_4\) breaks strong connectivity of the
singleton-edge dependency graph and hence changes the closure of some singleton
(because closure from \(\{x\}\) equals the reachable set from \(x\)); for
\(R_{2+3}\), removing \(a\to b\) makes \(b\) unreachable from \(\{a,c,d\}\)
within the 4-cycle plus chords, removing \(b\to a\) makes \(\{b\}\) unable to
reach others, and removing any of \(a\to c,c\to d,d\to a\) breaks reachability
around the 3-cycle; check directly. (3) Exhaustive finite scan by the lab and
independently by the checker. (4) Follows. \(\square\)

**Relation to seeding sets.** Fontana & Buss (1994, p.759) report that all
organizations observed in their λ-calculus experiments had a unique
self-maintaining seeding set. That observation concerns their particular
λ-calculus experiments; Theorem 5(2)–(3) concerns a different finite object—
minimal reaction bases for a behavior—and shows minimal bases can be multiple,
of different sizes, and non-isomorphic even when behavior and organizations are
identical. It does not contradict their seeding-set observation, but it shows
that the uniqueness of minimal construction descriptions is not a general
property of finite production fabrics.

---

## 3. What the independent formulation itself says (before comparison)

Reading the results together:

1. **A derived realization fiber is too coarse for the central phenomenon.**
   Closure behavior is schedule-independent and exact, but it cannot see
   renewal (Theorem 1), cannot see direct construction relations (Theorem 5),
   and even organizations are not a function of behavior. Any "necessary
   structure across all realizations of a behavior" claim must be restricted to
   invariants of the closure operator (closed sets, the closure lattice,
   saturation bound, etc.); renewal and construction live on extra structure.
2. **Finite endogenous sustainability requires feedback.** In finite source-free
   fabrics, nonempty organization forces a directed dependency cycle (Theorem
   2), but cycles are not sufficient; existence of an organization is a fixed
   point condition (not a simple graph property). Infinite descending chains
   evade the cycle condition and defeat every finite certificate.
3. **Sustained and generative split in monotone fixed-type fabrics.** A closed
   organization cannot expand; expansion comes from non-closed self-producing
   seeds and saturates in at most \(|X|\) additions (Theorem 3). Open-ended
   generativity therefore requires leaving monotone fixed-type closure:
   consumption/turnover, new-type construction, or a meta-level fabric
   operation.
4. **Spectators and raw noise can be excluded exactly, up to separable
   witnesses.** Interactional closure \(\mathrm{cl}^{+}\) ignores source
   reactions, and \(X\)-relative interactional generativity is invariant under
   disjoint spectator extensions (Theorem 4); an arbitrary spectator component
   can add only independent \(Z\)-supported witnesses, which a non-separability
   clause excludes. This gives an exact non-spectator witness class
   (self-producing non-closed seeds) rather than a verbal stipulation.
5. **Construction must be pre-structure, not derived.** Minimal bases are
   non-unique and non-isomorphic (Theorem 5), so a constructional-dependence
   relation \(C\) is an additional structure on (not a function of) a behavior
   fiber.

---

## 4. Exact lab evidence (summary; commands and outputs in §7)

Lab directory: `experiments/computation_as_spacetime/wave8/W8_K_fresh_alternative/`.

- `cpf_lab.py`: deterministic stdlib implementation of closure, interactive
  closure, self-production, organizations, dependency graphs, saturation
  rounds, asynchronous terminal-state exploration, twelve named cases, full
  \(n=2\) source-free scan (4096 fabrics), bounded \(n=4\) singleton-edge
  minimal-basis scan (4096 fabrics), and spectator checks. Writes
  `results.json`.
- `check_cpf.py`: independent checker that does **not** import `cpf_lab.py`;
  re-implements closure by intersecting all closed supersets, acyclicity by DFS
  colouring, the \(n=4\) scan by graph reachability/strong connectivity, and
  re-runs the \(n=2\) scan and asynchronous terminal checks. Result:
  **140 independent checks passed**.
- Key exact outputs:
  - `n=2`: 12 possible source-free reactions, 4096 fabrics, 4 distinct
    closure behaviors, max fiber 2304, fiber-size histogram
    \(\{256:1, 768:2, 2304:1\}\), 3 of 4 fibers with organization variation,
    0 acyclic-with-organization, 32 cyclic-without-organization, max
    saturation rounds 1, all 16,384 fabric/seed terminal saturations unique,
    0 self-producing-seed closures failing to be organizations.
  - `n=4` singleton-edge scan: 1606 solutions, 58 inclusion-minimal bases,
    sizes \(\{4:6, 5:36, 6:16\}\); `cycle4` and `two_cycles4` both minimal,
    same behavior, same organizations.
  - `source_masked_F1` / `source_masked_F2`: same full closure behavior, no
    nonempty organizations, different interactive closure on `{a}`
    (`{a}` vs `{a,b}`).
  - spectator checks: base `Fsustain` non-generative; latent spectator and
    noise-source spectator cannot create interactional generativity while
    preserving interactive behavior on old types; noise source gives full
    closure \(\varnothing\mapsto\{z\}\) but interactive closure
    \(\varnothing\mapsto\varnothing\); `Fexpand` remains interactionally
    generative with a latent spectator added; a generative spectator component
    (`z->z`, `z->w`) yields the expected separable global witness
    (`{z}->{z,w}`) while \(X\)-relative interactive behavior on `{a}` is
    unchanged (Theorem 4 caveat).

Both scripts run in well under a second and use only the Python standard
library. All finite numbers above are bounded-scan facts for the named
universes.

---

## 5. Comparison to the prevailing carrier/fiber schema and W8-A construction relation

*(Written after §§1–4 were fixed. At the time of writing, no `W8-A` note was
present under `notes/computation_as_spacetime/wave8/`; only `W8-I` and this lane
existed. The comparison therefore uses the prevailing schema and Wave-7
consolidation in `manuscript_causal_fabric.md` §2.1 and §16, the Wave-7 open
list, and the W8-A specification in `WAVE8_BRIEF.md`. No Wave-6/7 synthesis file
was read before §§1–4 were fixed.)*

### 5.1 What the CPF formulation is in the prevailing schema

The prevailing layered carrier is
\(\mathfrak F=(E,\mathcal C,\ell,\mathcal I,O,\mathrm{Obs})\)
(manuscript §2.1): event tokens \(E\), admissible-history family
\(\mathcal C\), local interface data \(\ell\), intervention architecture
\(\mathcal I\), observer architecture \(O\), and observation semantics
\(\mathrm{Obs}\). Wave 7 uses the behavior-indexed realization-fiber
reformulation \((\mathfrak B,\mathfrak R,R,\mathrm{Obs},c)\) (manuscript
§16.1): necessity is constancy on a realization fiber over a declared behavior
at a declared budget/observation/encoding; obstruction is fiber emptiness;
generativity is a progressive path/family in the fiber with a declared
quantifier.

A catalytic production fabric \(F=(X,R)\) can be presented as a
**specialization** of that schema, not an object outside it:

- the event tokens are reaction firings; admissible configurations are firing
  histories generated by the production relation (monotone, conflict-free in
  the non-consuming reading); causal order is production ancestry;
- \(\ell\) is the local enabling scope \(A\) and product \(B\) of each
  reaction; \(O\) is the knockout/supply observer; \(\mathcal I\) is the
  family of seed/knockout interventions followed by saturation;
- \(\mathrm{Obs}(F)=\mathrm{cl}_F\) is the closure operator (the full table
  on \(2^X\)); the realization fiber is \(\{F:\mathrm{cl}_F=c\}\).

Thus the CPF realization fiber is an instance of the Wave-7 fiber over \(\mathrm{cl}\).
The difference is ordering and vocabulary: the prevailing carrier begins with
event occurrence/histories and derives effective dependence; the CPF
specialization begins with production rules and distinction types and derives
the monotone event order, closure behavior, and organizational predicates. It
also sits close to the static RAF/genRAF closure used in W7-K (manuscript
§16.7: `CRS_neg` maxRAF non-generative, `CRS_pos` genRAF exists) and to
Dittrich & Speroni di Fenizio's chemical organization theory and Fontana–Buss
organizations (cited in §1.3). It is therefore neither novel in vocabulary nor
a replacement for the carrier; it is a deliberately simplified carrier in which
exact fiber and organizational boundaries can be stated and checked.

### 5.2 Relation to the Wave-7 forcing/recoverability criterion (W7-B)

W7-B (manuscript §16.2) proves: for a nonempty fiber \(F=\mathfrak R_b(c_0)\), a
functional \(G\) is forced by \((b,c_0)\) iff it is \(\mathrm{Obs}\)-recoverable
on \(F\) (\(\ker(\mathrm{Obs}|_F)\subseteq\ker(G|_F)\)) **and** its induced
value is constant on \(\mathrm{Obs}(F)\) (Thm 1.1); forcing is strictly stronger
than recoverability for multi-profile tasks; selection triviality makes forcing
vacuous if the behavior space is the full powerset of realizations.

CPF gives exact finite witnesses for this criterion in a closure carrier:

- **Closed sets and the closure operator survive the fiber.** The fixed points
  of \(\mathrm{cl}\), the closure lattice, the behavior \(\mathrm{cl}\) itself,
  and the saturation bound \(\le|X|\) are constant across a closure fiber by
  definition (they are \(\mathrm{Obs}\)-recoverable).
- **Renewal and organizations do not.** Theorem 1 gives \(F_0,F_1\) in one
  closure fiber (identity \(\mathrm{cl}\)) with no nonempty organization in
  \(F_0\) and \(\{a\}\) an organization in \(F_1\). Hence “is there a
  self-producing organization?” is **not** \(\mathrm{Obs}\)-recoverable from
  \(\mathrm{Obs}=\mathrm{cl}\); no forcing theorem can derive it from closure
  behavior. This is a sharper warning than geometry non-forcing: it concerns
  the basic predicate “is an organization”, not a metric or topology.
- **Direct construction structure does not.** Theorem 5 gives fiber-internal
  pairs (cycle vs complete digraph on 3 types; 4-cycle vs two-cycle chorded
  basis on 4 types) with the same closure behavior and the same saturation
  organizations but non-isomorphic direct reaction relations (and different
  base cardinalities on \(n=4\)).
- **Bounded evidence that fiber variation is not rare.** Over all 4096
  source-free \(n=2\) fabrics, 3 of the 4 closure behaviors have a fiber with
  differing nonempty-organization sets. This is a bounded scan, not an
  all-\(n\) theorem.

The CPF results therefore *confirm* W7-B's grammar: necessity is observational-
and class-indexed. They locate the exact observational boundary for closure
observers: closure behavior forces only closure invariants, not renewal,
organization, or direct construction. In W7-B terms, an observer who also sees
reaction labels or direct producers would have a finer \(\mathrm{Obs}\) and
could recover them; our negative claim is relative to the declared
\(\mathrm{Obs}=\mathrm{cl}\), as required by the program's discipline.

### 5.3 Relation to W7-E minimum bases

W7-E (manuscript §16.6) shows least-cardinality proper ACF bases need not be
unique: the 16-event prime PES `W_prime` has two non-isomorphic 8-event minimum
bases. CPF Theorem 5 is an analogous minimal-generator non-uniqueness result in
a different carrier: where the reaction universe is the 12 singleton edges on 4
types, the behavior “every nonempty seed saturates to all 4 types” has 1606
realizing subsets, 58 inclusion-minimal bases, and size distribution 6 of size 4,
36 of size 5, 16 of size 6; the explicit witnesses are a 4-cycle and two
cycles sharing a vertex. This supports the robustness of the W7-E phenomenon
(non-uniqueness and non-isomorphism of minimal bases) across carriers, while
remaining a bounded \(n=4\) scan and not a general uniqueness classification.
The difference is also clear: W7-E minimizes event count in a prime conflict
fabric/ACF base; CPF minimizes reaction subsets generating a closure behavior.

### 5.4 Relation to W7-F organized generativity, spectator hardening, and W8-A's second relation C

The Wave-7 organized-generativity criterion \(OG_0^{\forall\infty\exists}\) is a
five-conjunct predicate (non-vacuity, persistence, local repair, bounded
constructor schema, novelty) and is explicitly weak (manuscript §16.4).
Spectator hardening \(H\) sends any computable tree fabric to a locally
repairable block-hardened stack with a one-bit constructor and satisfies
\(OG_0^{\forall\infty\exists}(H(T))\Leftrightarrow GA^{\forall\infty\exists}(F_T)\),
so \(OG_0\) is satisfied by hardened pure-noise fabrics; \(Const_1\) (an exact
non-spectator/interactional closure condition) is named but remains open. W7-L
proposes a class-indexed two-relation framework: realization \(R\) plus a second
construction/task-implementation preorder \(\preceq\) recording how new
organization is built from prior modules and fresh input, with explicit
factorization/spectator, interactional-closure, quantifier, resource/encoding
and meaningful-regularity clauses. W8-A is asked to formalize a second relation
(constructor/implementation \(C\), task-implementation preorder, or
non-factorizable dependence) and either construct a non-vacuous witness
excluding spectator hardening and raw free-noise branching or prove an exact
no-go/obstruction for declared classes.

CPF contributes four exact structural constraints for that program:

1. **A candidate direct \(C\) is fiber-internal and non-identifiable.** The
   direct production relation
   \(x\rightsquigarrow y\) iff some reaction has \(x\) as reactant and \(y\)
   as product (or, richer, the reaction hypergraph with full reactant/product
   sets) is distinct from the reachability/closure behavior: Theorem 5 exhibits
   non-isomorphic \(C\) with identical closure behavior and organizations. If
   \(C\) is a relation on **behaviors** (e.g. “behavior \(b\) constructs
   \(b'\)”) it is underdetermined by these lifts; if \(C\) is a relation on
   **realizations/types** it can distinguish fiber members, but its choice is
   extra structure, not recovered from \(\mathrm{Obs}=\mathrm{cl}\). This is
   exactly the kind of “second relation beyond \(R\)” W8-A seeks, and it shows
   why it cannot be reduced to a function of behavior.
2. **A transitive construction preorder collapses to behavior only in
   source-free fabrics, and never records direct construction.** If \(C\) is
   defined by \(S\preceq T\) iff \(T\subseteq\mathrm{cl}^{+}_F(S)\)
   (interactive generation), then in source-free fabrics
   \(\mathrm{cl}^{+}=\mathrm{cl}\), so \(\preceq\) is determined by closure
   behavior (via reachability). With source reactions, \(\mathrm{cl}^{+}\) is
   not in general determined by full \(\mathrm{cl}\) (the source-masking
   observation after Theorem 1: a source can hide a direct reaction), so even
   this preorder needs extra source/non-source data. In either case it records
   reachability, not direct construction or minimal generators. CPF therefore
   diagnoses a fork for W8-A: a reachability-style preorder adds no information
   beyond behavior when no sources are present (and needs extra source data
   otherwise); a direct/minimal-basis relation is not identified by behavior
   and needs additional axioms or a canonicalization rule (and has 58 minimal
   bases in the bounded \(n=4\) example).
3. **Spectator/source exclusion has a clean exact analogue, but only at finite
   monotone scope.** Theorem 4 defines interactional closure \(\mathrm{cl}^{+}\)
   by ignoring source reactions and proves \(X\)-relative interactional
   generativity invariant under disjoint spectator extensions; a spectator
   component can add only independent \(Z\)-supported witnesses (excluded by a
   non-separability clause), and raw noise sources (\(\varnothing\to z\)) can
   produce an organization from \(\varnothing\) under full closure but not under
   \(\mathrm{cl}^{+}\). This autonomously recovers the same structural
   requirement as W7-F/W7-L (a criterion must not count spectator components or
   source-only production) and gives a non-vacuous finite witness:
   in \(F_{\mathrm{exp}}\), \(\{a\}\) is a non-closed self-producing seed with
   \(\mathrm{cl}^{+}(\{a\})=\{a,b\}\).
4. **But sustained closure and strict expansion cannot coincide in this
   finite monotone carrier.** Theorem 3 shows every closed organization is
   absorbing: no closed organization can generate a strictly larger
   organization inside the same fixed type set by monotone production; every
   expansion saturates in at most \(|X|\) rounds. Thus CPF is **not** a solution
   to W7-F's organized-generativity problem and does not produce a
   `Const_1`/ULRF witness. It instead gives an exact simple reason why a
   second relation cannot be a monotone closure/reachability relation on a
   fixed type set: one must add non-monotone loss/consumption, an unbounded new
   type universe, or a meta-level fabric-construction operation. This is
   consistent with W7-F's trilemma (total continuation, full-stage repair,
   conflict-robust novelty cannot all hold in the declared effective classes)
   at a much simpler, non-computability, set-closure level; it is **not** a
   proof or instance of the W7-F no-go theorems, which quantify over different
   classes (computable trees, effective ULRF, repair quantifiers).

**What CPF does not supply to W8-A.** It does not define a higher-order
constructor relation “computation constructing computation” where the product
is a new rule/fabric rather than a type; it does not handle new reaction rules,
process rewriting, task-implementation preorders, or the infinite/effective
ULRF quantifiers; and it does not give an axiom system for \(C\) beyond the
constraints above. It does not resolve `Const_1` or `OG_0`. It offers a finite
monotone boundary and exact witnesses that any second-relation proposal should
pass or explicitly exclude: (i) cannot be behavior-determined if it is direct;
(ii) collapses to behavior if it is reachability-transitive; (iii) must ignore
spectator components and source-only production; (iv) cannot make a closed
organization strictly expand within the same fixed finite type set.

### 5.5 What survives and what changes

**Survives.**

- The layered separation observable behavior / causal realization /
  representation; CPF keeps it and gives a finite exact instance.
- The Wave-7 behavior-indexed realization-fiber grammar as a discipline:
  necessity = fiber constancy, obstruction = fiber emptiness, generativity =
  declared path/family. CPF fibers instantiate it, and Theorems 1 and 5 are
  sharp fiber-constancy failures for \(\mathrm{Obs}=\mathrm{cl}\).
- The non-forcing lesson (W7-B) and the minimal-base non-uniqueness phenomenon
  (W7-E), now in a closure/reaction carrier.
- The spectator-hardening diagnosis (W7-F) in an exact finite form (Theorem 4,
  with \(X\)-relative/non-separable invariance and the separable-witness caveat).
- The program's pluralism/no-single-ontology verdict: CPF is a provisional
  specialization, not a replacement; it is open to a multiset/flux refinement
  (Dittrich) and to Petri-net consumption/conflict.
- The finite/infinite and existence/accessibility distinctions: the infinite
  descending-producer example (Theorem 2(3)) is an organization in the complete
  fabric while every finite induced subfabric has none.

**Changes / new boundaries.**

- **The closure fiber is too coarse for organization itself, not only for
  geometry/generativity.** Even “is there a nonempty self-producing
  organization?” varies across a closure-behavior fiber (Theorem 1; 3 of 4
  \(n=2\) behaviors). Any future claim that organizational necessity is
  determined by plain behavior/intervention profile must either refine
  \(\mathrm{Obs}\) to include production/renewal structure or restrict to
  closure invariants (closed sets, closure lattice, saturation bound).
- **Direct constructional dependence is strictly underdetermined and
  non-canonical from behavior.** Minimal bases can be multiply realized,
  non-isomorphic, and of different cardinality (Theorem 5). If W8-A needs a
  canonical construction relation, CPF shows it must carry selection axioms or
  live on intensional realizations; behavior alone will not pick it out.
- **Monotone fixed-type closure cannot host sustained+generative organization.**
  Absorption (Theorem 3) is an exact boundary that redirects the two-relation
  program toward non-monotone loss/turnover or higher-order type construction.
- **A reachability preorder is not enough.** In source-free fabrics a transitive
  “generates” preorder \(S\preceq T\) via closure is behavior-determined; with
  sources, interactive closure itself is not determined by full closure
  (source-masking). In neither case does a reachability preorder record direct
  support or minimal generators; the relevant second relation must record
  direct/rule-level construction, not merely reachability.
- **Finiteness is load-bearing for cycle necessity.** Finite source-free
  sustained organization requires a dependency cycle, but infinite acyclic
  descending chains support organization with no finite organization
  substructure; finite-certificate necessity theorems do not auto-extend to the
  complete fabric.

### 5.6 Status relative to W8-A (**STALE AS ORIGINALLY WRITTEN**; updated post hoc)

> **Status note (audit-fix pass).** The original paragraph below was written
> before the W8-A note existed; it is retained verbatim as a historical record
> and is **stale**. The actual comparison against the completed, post-review
> W8-A note follows it.

*Original text (stale, preserved):* No W8-A note existed when this comparison was written (only `W8-I` and this lane
under `wave8/`). If W8-A later defines a relation \(C\) on realizations/types
or a non-factorizable constructional preorder, the CPF comparison can be checked
against §5.4: (i) whether \(C\) is direct (non-transitive) or reachability-like;
(ii) whether it is \(X\)-relative/non-separably invariant under spectator
extensions and source reactions (separable spectator witnesses excluded);
(iii) whether its minimal bases are unique/canonical or admit the non-unique
non-isomorphic family of Theorem 5; and (iv) how it avoids the monotone
absorption boundary of Theorem 3 by adding consumption, new types, or
higher-order construction. Until W8-A settles those points, the
constructional-dependence relation remains open across the two formulations.

*Actual comparison to the completed W8-A note (`W8-A_constructional_dependence.md`, post adversarial corrections; added in the audit-fix pass):*

(i) **Direct vs reachability-like.** W8-A defines `Dep_rho(i)` directly from
survivor variation over a declared damage/repair datum (Defs. 2.4-2.5), with
`Dep_rho(i) subseteq S \setminus\{i\}` and no transitive closure; it is a direct
block-dependency relation, not a reachability preorder. Its behavior-level
candidates `preceq_ref` and `preceq_impl` are preorders (transitive by
definition), and `preceq_impl` is power-nonincreasing along single-prior oracle
chains (Theorem 4.2; orientation `b_n preceq_impl b_{n+1}`, strict upward step
`b_{n+1} prec_impl b_n` requires a new primitive), so the semantic candidate is
reachability/reduction-like, not ascending direct construction. W8-A therefore
confirms CPF's section 5.4 point that a direct/rule-level relation is needed:
its only direct candidate is `Dep_rho`, while its semantic preorders do not
supply ascending construction.

(ii) **Spectator/source invariance and non-separability.** W8-A's `Dep_rho` is
defined per stage block triple and decomposes as a disjoint union of stage `K3`
components with no cross-stage edges (lab Part C), i.e. it is stagewise
separable. Its `H(T)`/`F_B` exclusion holds only in the un-padded class under
single-copy-per-block damage (`Dep=empty` there; `H(T)` is coordinate-injective
and Lemma 2.6(b)'s `|D|<=1` hypothesis is load-bearing -- with multi-block
damage the exact three-replica counterexample gives nonempty `Dep`), and
`F_Delta(T)` is a uniform parity hardening of any tree with
`OG_1^{dep}(F_Delta(T)) <=> GA(F_T)` (Theorem 3.5). So `Dep_rho` is **not**
non-separably invariant under finite stagewise gadget attachment; it fails the
CPF spectator-non-separability requirement in the same bolt-on sense W8-A
records. W8-A does not have CPF's clean X-relative spectator invariance for a
direct relation.

(iii) **Minimal bases.** W8-A does not develop minimal bases. Its parity-vs-
replica separation (Lemma 2.7, Theorem 3.1) shows `Dep_rho` is not determined
by `(R, Obs)` and has a rigid minimal binary three-block witness, but not that
construction bases are unique. CPF Theorem 5's non-unique non-isomorphic
minimal bases (`R_4` vs `R_{2+3}`; 58 inclusion-minimal bases in the bounded
`n=4` scan) therefore remains an independent constraint on any canonical
construction relation; W8-A neither supplies a selection axiom nor refutes it.

(iv) **Monotone absorption boundary.** W8-A adds no consumption, loss or
new-type construction; `F_Delta` is a coding layer over raw branch noise with
canonical prefix-table types, and its `OG_1^{dep}` witness has the same `GA`
rate as its underlying tree (Theorem 3.5). It does not escape CPF Theorem 3's
monotone fixed-type absorption boundary. Conversely, CPF's Theorem 3 boundary
and its separate-direct-construction result do not refute W8-A's remaining
open target (semantic joint construction from at least two incomparable prior
resources, not ruled out by Theorem 4.2); both point to a non-monotone/multi-
resource carrier with a direct, non-separable relation.

*Updated verdict.* The two formulations converge on the same obstruction:
closure/`Dep` behavior underdetermines renewal, organization and direct
construction (W8-A Lemmas 2.6-2.7, Proposition 3.4; CPF Theorems 1 and 5); a
direct relation is needed rather than a reachability preorder; spectator/gadget
separability must be excluded; and monotone fixed-type closure cannot host both
sustained and generative organization. Neither formulation supplies the missing
non-separable semantic relation or a witness; this comparison is now actual,
not prospective.

---

## 6. Limits, failures, unresolved questions

- **Model class limits.** The CPF model is set-theoretic and monotone in runs;
  it omits stoichiometric mass balance, rates, consumption/resource conflict,
  timing, and spatial/relational embedding. Dittrich & Speroni di Fenizio's
  general flux self-maintenance is strictly richer; our results are exact for
  the catalytic-flow-style set abstraction and should not be quoted as
  theorems about all reaction networks.
- **Intervention semantics is a choice.** Theorem 1 says renewal is invisible
  to knockout/supply-to-saturation closure behavior. An observer with access to
  direct reaction labels or to the identity of the producer of each type would
  see more. The boundary is relative to the declared behavioral semantics.
- **Bounded scans.** The exhaustive \(n=2\) scan covers all 12 source-free
  reactions on 2 types; the \(n=4\) scan covers only singleton→singleton
  reactions (12 possible edges); no general \(n\) counts or classifications are
  claimed. The infinite descending-chain example is a paper proof, not a
  finite verification; no machine check of infinite objects is claimed.
- **Cycle necessity is one-way.** We did not obtain a simple graph-theoretic
  iff for organization existence; the exact condition is the fixed-point
  predicate “∃ nonempty closed self-producing \(S\).” Dittrich & Speroni di
  Fenizio (2007, §5.2, p.34) already note computational difficulty for finding
  all organizations; we make no complexity claim.
- **Interactional generativity definition.** “Interactional generativity”
  is one proposed definition chosen to exclude spectators and free noise. It
  is not claimed to capture all senses of generativity; higher-order
  construction of new types/fabrics is outside the fixed-\(X\) model.
- **No novelty claim.** Closure, closed sets, self-maintenance, organizations,
  RAF sets, and seeding sets are established in the cited literature. Exact
  finite boundary results (Theorems 1–5) are derived here independently; no
  claim of first discovery in the literature is made.
- **No physical claims.** Nothing here is a claim about quantum-gravity,
  curvature, Lorentzian geometry, agency, or evolutionary selection. Low
  diameter, syntactic dependency, effective dependence, and realized
  correlation are not conflated; no spatial dimension is inferred.

**Unresolved / next-question candidates.**

1. A *non-monotone* production fabric (consumption/decay plus renewal) that
   admits both closed self-production and strict expansion; does it have a
   canonical minimal realization or bisimulation-type quotient? Not proved
   here.
2. A structural characterization (or complexity classification) of the
   existence of a nonempty organization in finite source-free fabrics, beyond
   cycle necessity and fixed-point enumeration.
3. Which additional invariants of closure behavior *are* forced across fibers
   (closed sets, closure lattice, saturation depth, lattice of closed sets vs
   organizations) and whether they suffice for any nontrivial necessity
   theorem.
4. Integration with a resource/cost model (Petri-net P/T-invariants,
   stoichiometric flux) and with the program's existing functional-chart and
   observer-accessibility framework; not attempted in this lane.
5. Comparison to a prevailing relation \(C\) once W8-A lands; see §5.

---

## 7. Exact commands and file list

Files created by this lane (no prior files edited; no commit):

- `notes/computation_as_spacetime/wave8/W8-K_fresh_alternative.md` (this note)
- `experiments/computation_as_spacetime/wave8/W8_K_fresh_alternative/cpf_lab.py`
- `experiments/computation_as_spacetime/wave8/W8_K_fresh_alternative/check_cpf.py`
- `experiments/computation_as_spacetime/wave8/W8_K_fresh_alternative/results.json`

Commands run (from repository root):

```bash
cd experiments/computation_as_spacetime/wave8/W8_K_fresh_alternative
python3 cpf_lab.py
python3 check_cpf.py
```

Validation evidence:

- `python3 cpf_lab.py` exits 0, writes `results.json`; prints deterministic
  summary of 12 cases, `n2_scan`, `x4_minimal_basis_scan`, `spectator_checks`.
- `python3 check_cpf.py` exits 0 and prints
  `ALL CHECKS PASSED (140 independent checks)` plus independently recomputed
  \(n=2\) and \(n=4\) counts matching `results.json`.
- `results.json` SHA-256 (post-final lab run):
  `166eb5928026985f4e4358590f3db35c0910df6578d2997a4ad5bc08df8b9955`.
  Repeated runs of `python3 cpf_lab.py` produced byte-identical results in this
  session (checked by repeated `sha256sum`).

Exact primary-source evidence recorded (see §8 for full bibliography):

- Dittrich & Speroni di Fenizio (2007): Def. 1 (PDF p.4), Defs. 3–4 (p.6),
  Def. 6 (p.7), Def. 13 (p.11), Def. 16 (p.12), Lemma 19 (p.12), Def. 20 and
  Defs. 22–23 (p.13–14), Lemma 24 (p.14), Lemma 27 (p.15), Prop. 32 (p.18),
  Theorem 42 (p.23), computational complexity (p.34).
- Hordijk (2023): CRS and closure (p.2), RAF definition (p.2–3), unique maximal
  RAF (p.4), subRAF/iRAF and partial order (p.4–5).
- Fontana & Buss (1994): organization as dynamically maintained algebraic
  structure (p.759), self-maintenance vs reproduction (p.759), seeding sets
  (p.759), food/non-consumption assumption (p.760).

---

## 8. Primary literature (verified locators)

1. P. Dittrich and P. Speroni di Fenizio, “Chemical organization theory:
   towards a theory of constructive dynamical systems,” *Bulletin of
   Mathematical Biology* 69(4):1199–1231 (2007). DOI
   `10.1007/s11538-006-9130-8`; arXiv:q-bio/0501016. PDF read:
   <https://users.fmi.uni-jena.de/~dittrich/p/DS2007.pdf>. Exact definitions
   and page markers recorded above; note their self-maintaining is a
   stoichiometric flux condition (Def. 10), not the set-level producer
   condition used here, and our organization corresponds to their catalytic
   flow special case via Lemma 27.
2. W. Hordijk, “A Concise and Formal Definition of RAF Sets and the RAF
   Algorithm,” arXiv:2303.01809 (2023), 7 pp. PDF read:
   <https://arxiv.org/pdf/2303.01809>. CRS tuple, closure and RAF condition
   (pp.2–3), unique maxRAF (p.4), iRAF/subRAF poset (pp.4–5). Original result:
   W. Hordijk and M. Steel, “Detecting autocatalytic, self-sustaining sets in
   chemical reaction systems,” *Journal of Theoretical Biology* 227:451–461
   (2004), DOI `10.1016/j.jtbi.2003.11.020` (cited via Hordijk 2023; the 2004
   publisher PDF was not directly retrievable in this session).
3. W. Fontana and L. W. Buss, “What would be conserved if ‘the tape were played
   twice’?” *PNAS* 91:757–761 (1994). PDF read:
   <https://chorasimilarity.wordpress.com/wp-content/uploads/2025/12/fontana-buss-1994.pdf>
   (also indexed at <https://sites.santafe.edu/~walter/Papers/tape.pdf>).
   Seeding sets and self-maintenance on p.759; non-consumption/food assumption
   p.760.
4. Standard Petri-net T-invariant/P-invariant terminology was checked against
   secondary web sources for orientation only; no theorem in this note relies
   on it, and no primary Petri-net source is claimed to have been read in full.

---

## 9. Acceptance summary (lane)

This lane delivers an independent alternative formulation (catalytic
production fabrics), exact finite theorems and counterexamples with proofs, a
deterministic stdlib lab plus independent checker, verified primary-source
locators for neighboring formalisms, and an explicit comparison section (§5)
to the prevailing schema/W8-A. It does not claim completion of the overall
program and does not edit prior files.
