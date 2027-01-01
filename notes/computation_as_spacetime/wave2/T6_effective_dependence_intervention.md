# T6 — Coordinate-Free Effective Dependence and Intervention Theory

*Wave 2, Theory T6. Read `DIRECTION.md`, `COMPUTATION_AS_SPACETIME_PROGRAM.md`, and `notes/computation_as_spacetime/wave2/WAVE2_BRIEF.md` in full; consulted Wave-1 F1, F2, F3, F4, H1, D4, G3, and the three Wave-1 syntheses. Scope: classical-definite local fabrics, finite/acyclic for the main theorems, with an explicit infinite-fabric and non-classical boundary in §7. No other file was modified; no commit.*

## 0. Orientation record

1. **Question from `DIRECTION.md`.** What must a causal fabric possess for coherent, extended, generative computation, and how can dependence, influence, and correlation be defined without supplied coordinates, a global clock, a lattice, or a preferred foliation? T6 takes the Wave-2 redirect literally: distinguish (i) **syntactic dependency** (declared scope/incidence), (ii) **effective influence** (interventional/counterfactual variation), and (iii) **realized correlation** (statistical or modal constraint in an ensemble of histories), formalize intervention semantics intrinsic to a local fabric, and characterize exactly when the three layers agree or diverge.
2. **Alternatives and assumptions.** (a) A local rule written with declared radius/scope (syntactic padding is allowed); (b) a local deterministic or relational mechanism with an intervention family (mechanism replacement vs. clamping vs. probe); (c) a passive realization (set of admissible histories or an ensemble). The base construction is a stable labelled event structure with finite local scopes, as in F4 §4 and `CANDIDATE_FOUNDATIONS_WAVE1.md` D1–D2/D7; the synchronous ECA spacetime is its declared specialization. The main theorems assume acyclicity, finite pasts, and all common causes represented as events; failure of these is treated in §5–§7.
3. **What counts as progress / boundary / failure.** Progress: a coordinate-free intervention semantics; exact inclusion theorems among the layers; exact agreement criteria (Boolean algebraic normal form; additive CA coefficients; Markov/faithfulness/interventional equivalence); and sharp divergence witnesses. Boundary: explicit examples where syntactic, effective, and realized layers differ (Rule 90/150, Life, Rule 110/204, XOR cycles, even parity, hidden common causes). Failure: identifying a declared dependency graph with causal influence, treating a single realized history as showing counterfactual dependence, or claiming an intervention response is determined by a correlation table alone.
4. **Avoiding proxy progress.** No theorem or example count is offered as progress. The load-bearing content is the layer definitions (§1), the ordering theorems and exact coefficients (§2–§3), the agreement/divergence characterization (§4–§5), and the non-identifiability results (§6). The examples are included only because each separates a specific layer or refutes a specific sufficiency claim.
5. **Unresolved.** A full stochastic/quantum intervention theory, a canonical normal form for arbitrary nonlinear local mechanisms, exact identifiability classes for infinite locally finite fabrics, and whether any notion of effective influence is intrinsic to a possibility fabric without a declared mechanism factorization (answered negatively in §6 for the classical case).

---

## 1. Local fabrics and the three layers

### 1.1 Local fabric without coordinates

**[DEF-1 Local fabric.]** A *local fabric* is a triple \(\mathfrak F=(E,\mathcal C,\ell)\), where:

- \(E\) is a set of **event occurrence tokens**;
- \(\mathcal C\subseteq\mathcal P(E)\) is a nonempty hereditary family of admissible finite histories (\(\varnothing\in\mathcal C\), \(C\in\mathcal C,\ D\subseteq C\Rightarrow D\in\mathcal C\)) — the possibility fabric of `CANDIDATE_FOUNDATIONS_WAVE1.md` D1;
- \(\ell\) assigns to each occurring event \(e\) a finite **enabling scope** \(X_e\subseteq E\), finite local state spaces \(A_x\) for \(x\in X_e\cup\{e\}\), and a local **mechanism relation**
\[
R_e\subseteq A_e\times \prod_{x\in X_e}A_x ,
\]
with the locality constraint \(X_e\subseteq \{x: x \text{ is a causal antecedent of } e\}\) (formally, \(e\)'s occurrence is secured by finitely many enabling events in \(X_e\), as in Winskel 1987 Def. 1.1.2 and F4 Def. 6). A history is a pair \((C,a)\) with \(C\in\mathcal C\) and \(a:C\to\bigcup A_e\) satisfying \(R_e\) for every \(e\in C\) whose enabling scope lies in \(C\).

No coordinates, node names, time indices, global clock, foliation, metric, or spatial lattice appear. A synchronous CA spacetime is the specialization in which events are \((t,x)\in\mathbb Z\times\mathbb Z\) and \(X_{(t+1,x)}=\{(t,x-1),(t,x),(t,x+1)\}\) (F1 §1; F4 §2.5); its time orientation and layers are part of the declared presentation, not of DEF-1.

For deterministic rules, write \(a(e)=f_e(a|_{X_e})\). For relational rules, \(R_e\) is set-valued. All definitions below are invariant under isomorphisms of \(\mathfrak F\) (bijections of \(E\) preserving \(\mathcal C\) and all \(X_e,R_e,A_e\)); see Proposition 1.

### 1.2 Intervention semantics intrinsic to a local fabric

Three distinct operations are often conflated. They are separated here because they yield different identifiability results.

**[DEF-2 Mechanism intervention (structural `do`).]** For \(e\in E\) and \(a\in A_e\), the *mechanism intervention* \(do(e:=a)\) replaces the local relation \(R_e\) by the constant relation
\[
R_e^{(a)}:=\{(a,\,u):u\in \prod_{x\in X_e}A_x\},
\]
leaving every other \(R_{e'}\) unchanged. The resulting local fabric is written \(\mathfrak F^{e\leftarrow a}\). Minimally, one may cut only a chosen subset of incoming ports in \(X_e\) rather than replacing the whole factor. This is the coordinate-free form of Pearl's \(do(X=x)\): the structural equation for \(X\) is replaced by the constant \(X=x\) while the other equations remain invariant (Pearl 2003, "Representing interventions", p. 116: "deleting certain functions from the model, replacing them by a constant \(X=x\), while keeping the rest of the model unchanged"). No external time or coordinates are needed; only the local factorization \(\ell\) is used.

**[DEF-3 Clamping/restriction intervention.]** The *clamping intervention* \(\mathrm{clamp}(e:=a)\) restricts the admissible history family to those histories with \(a(e)=a\):
\[
\mathcal C_{e=a}:=\{C\in\mathcal C:\exists a,\ (C,a)\text{ admissible and }a(e)=a\}.
\]
This preserves all local mechanisms and only filters histories. It agrees with mechanism intervention in deterministic acyclic fabrics for the intervened event and its descendants when the exogenous boundary is held fixed, but it does *not* break incoming arrows and can be empty when \(a\notin\Omega(e)\) (no feasible history). On cyclic or symmetric constraint fabrics it is symmetric in all variables and cannot orient (F4 Def. 4; §3.2 below).

**[DEF-4 Probe intervention.]** The *probe* semantics of G3 §1.3 adds a new control event with a finite interface to a target region and reads events in its causal future; it removes nothing from the existing fabric. Probe semantics is the natural fit for "entire fabric" histories in which an external `do` is not a deletion. For theorem statements below I use mechanism interventions (DEF-2) unless stated; the distinction from clamping is itself one of the T6 results (§3.2, §6).

**[DEF-5 Intervention family.]** An *intervention architecture* on \(\mathfrak F\) is a pair \(\mathfrak I=(\mathcal A,\mathcal R)\) where \(\mathcal A\) is a declared family of atomic mechanism interventions (each replacing a local factor or cutting a set of ports at finitely many events) and \(\mathcal R\) is a family of finite readout maps (what an observer records). This is the coordinate-free analogue of the intervention/test architecture of G3 Def. 1.2 and of the variable-set-relative interventionist definition quoted by Eberhardt 2013 p. 11 from Woodward 2003: \(X\) is a direct cause of \(Y\) with respect to \(V\) iff some intervention on \(X\) changes \(Y\) when all other variables in \(V\setminus\{X,Y\}\) are held fixed.

### 1.3 The three layers

**[DEF-6 Syntactic dependency.]** The *syntactic dependency graph* \(G_{\rm syn}\) has an edge \(u\to_{\rm syn}v\) iff \(u\in X_v\) (the declared enabling scope). If the scopes are unordered/local constraint scopes with no direction, use the incidence hypergraph or its primal graph (F4 Def. 2). \(G_{\rm syn}\) is the "could matter" layer; it is **presentation-relative** because a local rule can be written with padded scopes (a radius-1 rule can always be declared radius \(r\); Rule 204 \(f(\ell,c,r)=c\) can be written with three ports although the center is the only effective one; F1 C4).

Between \(G_{\rm syn}\) and event-level influence it is useful to distinguish a **rule-level essential dependency**:
\[
u\to_{\rm ess}v \iff u\in X_v\ \text{and}\ \exists\text{ a setting of }(X_v\setminus\{u\},e)\text{ and two values of }u\text{ changing the value of }R_v\text{ (or its forced output)}.
\]
For deterministic Boolean rules this is the support of the Boolean derivative \(\partial f_v/\partial u\not\equiv 0\) (Shmulevich & Kauffman 2004, p. 1, Eq. (1)). Thus \(X_v\) (declared scope) may strictly contain the essential set; and the essential set may strictly contain the single-context effective support of §1.4.

**[DEF-7 Effective influence.]** Let \(u,v\in E\), \(W\subseteq E\setminus\{u,v\}\) a contingency set, and \(a,a'\in A_u\) two feasible values (both extend to histories compatible with a common setting of \(W\)). Say

\[
u\rightsquigarrow_W v
\]

if the two mechanism interventions \(do(u:=a)\) and \(do(u:=a')\) (with the same allowed contingencies on \(W\)) yield different feasible/forced value sets at \(v\):
\[
\Omega_{\mathfrak F^{u\leftarrow a}}(v\mid W=w)\neq \Omega_{\mathfrak F^{u\leftarrow a'}}(v\mid W=w)
\]
for some feasible \(w\in\Omega(W)\), where the left/right sides are the sets of values of \(v\) in admissible histories after the intervention and clamping of \(W\). In deterministic single-valued fabrics this reduces to the counterfactual condition \(v_a(w)\neq v_{a'}(w)\). Define:

- **one-step effective dependence**: \(u\in X_v\) and \(u\) is essential for \(R_v\) in some context (history-level single-step analogue of \(\to_{\rm ess}\));
- **direct effective influence relative to \(V\)**: \(u\rightsquigarrow_{V\setminus\{u,v\}}v\), all other events in \(V\) held fixed by intervention (Woodward's direct cause at the event level);
- **total effective influence**: \(\exists W\subseteq E\setminus\{u,v\}\) such that \(u\rightsquigarrow_W v\) (a Halpern–Pearl-style "under some contingency" condition);
- **actual influence in a realized history \(C\)**: \(u\rightsquigarrow_W v\) evaluated at a context matching \(C\) on \(W\) (a token-level, context-relative notion).

This definition is context-dependent, relative to the mechanism factorization and intervention family, and **not assumed transitive**. It does not require coordinates, time labels, or a global order.

**[DEF-8 Realized correlation / modal constraint.]** Given a local fabric \(\mathfrak F\):

- the **modal support** is the set of admissible histories \(\mathcal C\) (or their readout projections); a **modal constraint** is a relation on readouts holding for every history in \(\mathcal C\) (e.g., global parity, an equality cycle, a 3-ary parity relation);
- a **realized correlation** is a property of a declared ensemble \(p\) on \(\mathcal C\) (or on exogenous boundary data): pairwise covariance/correlation, conditional dependence/independence, mutual information, or higher-order dependence;
- a **single actual history** \(C\in\mathcal C\) shows values, not counterfactual dependence; it cannot by itself establish any \(\rightsquigarrow\) claim without comparing alternative admissible histories or interventions (G3 §1; F4 Def. 5).

### 1.4 Coordinate-free invariance

**[PROP-1 Isomorphism invariance.]** Let \(\varphi:\mathfrak F\to\mathfrak F'\) be an isomorphism of local fabrics (a bijection of events preserving \(\mathcal C\), all scopes \(X_e\), and all local relations \(R_e\) up to the transported state spaces), and transport an intervention architecture \(\mathfrak I\) to \(\mathfrak I'=\varphi(\mathfrak I)\). Then:

1. \(\varphi\) maps mechanism interventions at \(e\) to mechanism interventions at \(\varphi(e)\) (and clamping/probe interventions analogously);
2. \(u\rightsquigarrow_W v\) in \(\mathfrak F\) iff \(\varphi(u)\rightsquigarrow_{\varphi(W)}\varphi(v)\) in \(\mathfrak F'\);
3. the modal support, all modal constraints, and all ensemble correlations of \(p\) are transported bijectively to those of \(\varphi_*p\);
4. \(G_{\rm syn}\) and the rule-level essential graph are transported as labelled graphs.

*Proof.* Direct from DEF-1–DEF-8: every clause is defined solely by the incidence, relations, and quantification over histories/interventions, all of which \(\varphi\) preserves by definition. \(\square\)

*Consequence.* The syntactic/effective/realized distinctions are intrinsic to the isomorphism class of a local fabric **together with its declared factorization and intervention architecture**. They are not intrinsic to the raw set \(\mathcal C\) alone (§6, Proposition 2). Coordinates, cell names, and time labels never enter; they are gauge in the sense of G4/D4.

---

## 2. Layer-ordering theorems

### 2.1 Influence implies ancestry; syntactic scopes are an upper bound

**[THEOREM 1 Layer ordering under local causality.]** Let \(\mathfrak F\) be a finite acyclic local fabric with finite scopes \(X_v\subseteq E\) and local rules \(R_v\) whose values depend only on \(X_v\) and \(v\). Let \(\preceq\) be the transitive closure of the relation \(u\preceq v\) iff \(u\in X_v\) (causal ancestry), and let \(\rightsquigarrow\) be total effective influence (DEF-7). Then:

1. **Effective \(\subseteq\) ancestry:** if \(u\rightsquigarrow v\) then \(u\preceq v\).
2. **Syntactic scope \(\subseteq\) ancestry:** if \(u\to_{\rm syn}v\) then \(u\preceq v\) (by definition of \(X_v\)).
3. **Non-transitivity:** \(\rightsquigarrow\) need not be transitive; its transitive closure \(\rightsquigarrow^*\) can strictly contain \(\rightsquigarrow\), while always \(\rightsquigarrow^*\subseteq\ \preceq\).
4. **Rule-level:** \(\mathrm{Ess}(v)\subseteq X_v\), where \(\mathrm{Ess}(v)=\{u\in X_v:u\to_{\rm ess}v\}\).

*Proof.* (1) Suppose \(u\not\preceq v\). Let \(D=\downarrow v=\{w:w\preceq v\}\), finite and acyclic. By induction in topological order on \(D\), no local rule at any \(w\in D\) depends on \(u\): \(X_w\subseteq\downarrow w\subseteq D\) and \(u\notin X_w\) for all \(w\in D\) (otherwise \(u\preceq w\preceq v\)). A mechanism intervention at \(u\) changes only \(R_u\), which is outside \(D\); hence every equation/relation for events in \(D\) is unchanged, so the feasible values at \(v\) are unchanged for any contingency \(W\). Contrapositive gives (1). (2) is definitional. (4) is immediate: essential means "in \(X_v\) and changes output in some context". (3) is witnessed exactly by Rule 90 below (and by cancellation generally; for actual causation under contingencies, Halpern & Pearl 2005, p. 1 explicitly note "causation is not always transitive" and defer to their Example 4.3). \(\square\)

**Scope caveats (load-bearing).**

- If *latent common causes* outside the fabric are admitted, clause (1) holds only in the enriched fabric that includes the latent event. On an observed subfabric, observed-level influence can appear without observed ancestry (Eberhardt 2013, Fig. 2 and PM1/PM2; §5.3 below). The theorem does not rule out hidden common causes; it locates where they must be represented.
- If local constraints may act outside the declared causal past (instantaneous nonlocal coupling), acyclicity/locality fails and (1) can fail (H1 §2).
- In a relational (set-valued) fabric, DEF-7 compares feasible value sets; for deterministic rules this is ordinary counterfactual variation. A separate stochastic intervention theory (distributions after interventions) is not developed here.

### 2.2 Boolean rule-level exact characterization: ANF and derivatives

Let \(f:\{0,1\}^k\to\{0,1\}\) be a deterministic Boolean local rule with declared scope \(X=\{1,\dots,k\}\). Over \(\mathbb F_2\), \(f\) has a unique algebraic normal form (ANF)
\[
f(x)=\bigoplus_{S\subseteq[k]} c_S \prod_{i\in S} x_i .
\]
Define the Boolean derivative \(\partial f/\partial x_i(x):=f(x)\oplus f(x^{(i\leftrightarrow 1-x_i)})\) (Shmulevich & Kauffman 2004, Eq. (1)). Define the **context support** \(\mathrm{Eff}_f(x):=\{i:\partial f/\partial x_i(x)=1\}\).

**[THEOREM 2 Boolean layers.]**
1. **Essential = ANF support:** \(i\in\mathrm{Ess}(f)\) iff some \(c_S=1\) with \(i\in S\). In particular \(\mathrm{Ess}(f)=\{1,\dots,k\}\) iff no declared variable is fictitious (no variable is absent from the ANF).
2. **Always-effective characterization:** \(\mathrm{Eff}_f(x)=\{1,\dots,k\}\) for **every** \(x\in\{0,1\}^k\) iff \(f(x)=c\oplus x_1\oplus\cdots\oplus x_k\) with \(c\in\{0,1\}\) (parity or its complement).
3. **Context variation:** for every \(f\) and every \(x\), \(\mathrm{Eff}_f(x)\subseteq\mathrm{Ess}(f)\subseteq X\). Both inclusions can be strict, and all patterns \(\{0\},\dots,k\) of \(|\mathrm{Eff}_f(x)|\) occur (examples below).
4. **Average influence (activity):** \(\alpha_i(f):=2^{-k}\sum_x \partial f/\partial x_i(x)=|\{x:\partial f/\partial x_i(x)=1\}|/2^k\) is the probability that flipping \(i\) changes \(f\) under the uniform distribution on contexts; the average sensitivity is \(\bar s_f=\sum_i\alpha_i(f)\). The layer "average influence" is rule-level and distribution-dependent, not event-level realized correlation.

*Proof.* (1) If \(i\) does not appear in the ANF, then \(f\) is independent of \(x_i\): flipping \(x_i\) leaves every monomial unchanged, so \(\partial f/\partial x_i\equiv0\). Conversely, if \(i\) appears, evaluate at \(x\) with all other variables \(0\): the terms containing \(i\) produce \(f(0)\oplus f(e_i)=c_{\{i\}}\) (plus higher monomials zero), so flipping \(i\) changes \(f\) in that context. (2) If \(\partial f/\partial x_i\equiv1\) for all \(i\), then \(f(x\oplus e_i)=f(x)\oplus1\) for every edge of the hypercube; starting from \(0\), any path to \(x\) gives \(f(x)=f(0)\oplus(\bigoplus_i x_i)\), independent of order. Conversely, parity has derivative \(1\) in every coordinate at every \(x\). (3) follows from (1)–(2) and examples. (4) is the definition; the final identity is Shmulevich & Kauffman 2004, Eq. (2)–(3) (under the uniform distribution, average sensitivity is the sum of activities). \(\square\)

**Immediate local examples.** Among 3-input Boolean rules:
- **Rule 150** \(f(\ell,c,r)=\ell\oplus c\oplus r\): parity of 3, so by Theorem 2(2) it is the **unique** 3-input rule (up to output complement) for which all three inputs are effective in every context. \(\mathrm{Eff}=X\) always; average activities all 1.
- **Rule 90** \(f=\ell\oplus r\): \(\mathrm{Ess}=\{\ell,r\}\); the center is fictitious (\(\partial f/\partial c\equiv0\)) even though it is syntactically in the radius-1 scope; left and right are effective in every context.
- **Rule 204** \(f=c\): \(\mathrm{Ess}=\{c\}\); both sides are fictitious, yet a radius-1 presentation puts all three in \(X\). This is the cleanest "declared scope \(\supsetneq\) essential scope" witness (F1 C4).
- **Rule 110** \(f\) has the Cook table \(000\mapsto0,001\mapsto1,010\mapsto1,011\mapsto1,100\mapsto0,101\mapsto1,110\mapsto1,111\mapsto0\). At context \((0,1,0)\), \(f=1\) and flipping either side gives \(f(1,1,0)=f(0,1,1)=1\), so \(\mathrm{Eff}=\{c\}\) (both neighbors inert), while each side is essential in other contexts; at \((1,1,1)\), \(f=0\) and flipping any of the three inputs gives 1, so \(\mathrm{Eff}=X\). This is the nonlinear-universal example of context-dependent effective dependence (F3 §3.1).
- **Any canalizing Boolean function** (Shmulevich & Kauffman 2004, p. 2: \(\exists i,u,v\) with \(x_i=u\Rightarrow f=v\)) has, at the canalizing context \(x_i=u\), all other coordinates ineffective; its average activities still distinguish the canalizing variable (expected activity \(1/2\) vs. \(1/4\) in their one-canalizing-variable example).

### 2.3 Spacetime effective influence in additive CA: exact coefficients

For a 1D additive CA over \(\mathbb F_2\), \(x^{t+1}_i=\sum_{j}\phi_j x^t_{i-j}\), the complete spacetime map is multiplication by the Laurent polynomial \(\Phi(S)=\sum_j\phi_j S^j\) on the shift \(S\) (F2 §1, citing Martin–Odlyzko–Wolfram 1984 §2). Iterating \(t\) steps gives

\[
x^t_i=\sum_{d} [\,S^{d}\,]\Phi(S)^t\; x^0_{i-d}\pmod 2 .
\]

Therefore the **exact total effective influence** of the initial event \((0,0)\) on \((i,t)\) (initial mechanism intervention at \((0,0)\) with all other initial cells fixed) is present iff the coefficient \([\Phi(S)^t]_{i}\equiv1\pmod2\). This holds because over \(\mathbb F_2\) the composition of linear rules is exactly \(\Phi^t\): cancellation of multiple paths is included in the coefficient, not ignored.

**[THEOREM 3 Additive-CA influence coefficients.]**
1. **Rule 90** (\(\Phi_{90}=S^{-1}+S\)): \((S^{-1}+S)^t=\sum_{k=0}^t \binom{t}{k}S^{t-2k}\). Hence \((0,0)\rightsquigarrow(i,t)\) iff the unique \(k=(t-i)/2\) is a **bitwise submask of \(t\)** (Lucas's theorem), i.e.
\[
\mathrm{Inf}_{90}(t)=\{\,t-2k : k\subseteq_{\rm bit} t\,\},\qquad |\mathrm{Inf}_{90}(t)|=2^{\mathrm{popcount}(t)} .
\]
The boundary events \(i=\pm t\) are always influenced; at \(t=2^m\), only \(i=\pm 2^m\) are influenced; at \(t=2^m-1\), every parity-compatible site in the syntactic cone is influenced. Total influence over \(t<2^m\) is \(3^m\) (F2 §3; MOW 1984 p. 219 for the associated fractal dimension \(\log_2 3\)).
2. **Rule 150** (\(\Phi_{150}=S^{-1}+1+S\)): influence support is the set of offsets with odd coefficient in \((S^{-1}+1+S)^t\), i.e. odd trinomial coefficients. First values: \(t=1:\{-1,0,1\}\) (size 3); \(t=2:\{-2,0,2\}\) (size 3); \(t=3:\{-3,-2,0,2,3\}\) (size 5). The center is effective at \(t=1\) and \(t=2\) but not at \(t=3\); the side offsets \(\pm1\) are effective at \(t=1\) but not at \(t=2,3\), although ancestry persists. (Exact integer/trinomial recurrence leads: Finch–Sebah–Bai 2008, flagged in F2; the values quoted here are direct mod-2 hand computation from \(\Phi_{150}^t\).)
3. **Non-transitivity:** for Rule 90 at \(t=2\), \((0,0)\rightsquigarrow(\pm1,1)\) and \((\pm1,1)\rightsquigarrow(0,2)\), but \((0,0)\not\rightsquigarrow(0,2)\) because \((S^{-1}+S)^2=S^{-2}+S^2\) has coefficient \(0\) at offset \(0\). Both paths cancel mod 2. Thus effective influence is strictly non-transitive and its transitive closure strictly overestimates it (F2 C1).
4. **Rule 150 vs. Rule 90:** Rule 150 has \(\mathrm{Eff}=X\) at the local-rule level in every context (Theorem 2), yet its spacetime influence support at \(t=2\) omits \(\pm1\) and at \(t=3\) omits \(\pm1\) — proving that local-rule universal sensitivity does **not** imply every ancestor is influential at later times. Rule 90 has the center fictitious at the rule level *and* omits it at every \(t\ge1\), and its global parity is forced (below).

*Proof.* (1)–(2) are the binomial/trinomial expansion mod 2: the coefficient of \(S^{t-2k}\) in \((S^{-1}+S)^t\) is \(\binom{t}{k}\bmod2\), and Lucas's criterion says \(\binom{t}{k}\) is odd iff every binary digit of \(k\) is at most the corresponding digit of \(t\). (3) is the \(t=2\) instance. (4) is the computations displayed. \(\square\)

**Finite-ring/topology caveat (realized structure depends on more than the rule).** On a periodic ring of \(N\) cells, the same local rule \(f\) has different kernel/image structure. Rule 90 has \(\gcd(S^N-1,S^{-1}+S)\) nontrivial for every \(N\) (image codimension 1 if \(N\) odd, 2 if \(N\) even; MOW 1984 Thms 3.1–3.2, 4.2; F2 §2). Rule 150 has \(\gcd(S^N-1,S^2+S+1)\neq1\) iff \(3\mid N\); hence it is reversible on an \(N\)-cycle iff \(3\nmid N\). For \(N=3\), the map is non-injective with a 2-dimensional kernel (the period-3 patterns \(011,101,110\) plus \(000\)); \(N=4\) is an involution; \(N=2\) is the identity. This is a realized-global-constraint phenomenon invisible in the local rule and in a single trajectory (F2 §2, citing MOW 1984 pp. 226–227, 241–242).

---

## 3. Life and XOR cycles: exact profiles

### 3.1 Conway's Game of Life: syntactic 9 inputs, context-dependent effective support

Life's local rule \(B3/S23\) on the Moore \(3\times3\) neighborhood is: a live cell survives iff the number \(c\) of live cells among its 8 neighbors is \(2\) or \(3\); a dead cell becomes alive iff \(c=3\). The local rule is symmetric in the 8 neighbors and depends only on \((x_{\rm center},c)\), so it factors through a 4-bit count function. The syntactic scope \(X_v\) is the full 9-cell neighborhood.

**[PROP-2 Life single-flip effective support.]** For a Life event \(v\) in a context with center state \(x_c\in\{0,1\}\) and neighbor count \(c\in\{0,\dots,8\}\), the set \(\mathrm{Eff}(v)\) of single-coordinate flips that change the next state is:

| center \(x_c\) | neighbor count \(c\) | \(\mathrm{Eff}(v)\) |
|---|---|---|
| 0 | 0, 1, 5, 6, 7, 8 | \(\varnothing\) |
| 0 | 2 | center + the 6 dead neighbors |
| 0 | 3 | all 8 neighbors |
| 0 | 4 | the 4 live neighbors |
| 1 | 0, 5, 6, 7, 8 | \(\varnothing\) |
| 1 | 1 | the 7 dead neighbors |
| 1 | 2 | center + the 2 live neighbors |
| 1 | 3 | the 5 dead neighbors |
| 1 | 4 | the 4 live neighbors |

*Proof.* Direct from \(B3/S23\). For example, at \(x_c=0,c=3\) (birth), flipping a live neighbor to dead gives \(c=2\) (output 0) and flipping a dead neighbor to live gives \(c=4\) (output 0), so all 8 neighbors change the output, while flipping the center to 1 gives a live cell with \(c=3\), which survives (output 1), so the center is inert. At \(x_c=1,c=1\) (a dying live cell), flipping any of the 7 dead neighbors to live gives \(c=2\), which survives (output 1), while flipping the single live neighbor gives \(c=0\) and the center flip gives a dead cell with \(c=1\); both remain 0. At \(x_c=1,c=3\) (survival), flipping a live neighbor to dead gives \(c=2\), which still survives (inert); flipping a dead neighbor to live gives \(c=4\), which dies (effective); flipping the center to 0 gives a dead cell with \(c=3\), which is born (output 1, inert). The remaining rows are the same case check. \(\square\)

**Consequences.** (i) \(\mathrm{Eff}(v)\) ranges over sizes \(0,2,3,4,5,6,7,8\) depending on context; the syntactic scope has size 9. (ii) In common contexts (dead cell with 0, 1, or \(\ge5\) neighbors; live cell with 0 or \(\ge5\) neighbors) **no single syntactic input is effective**, even though the rule is nonlinear and the declared neighborhood fully populated. (iii) The rule is symmetric in the 8 neighbors, so all 9 individual syntactic directed edges are not independent: the rule-level factorization through \((x_c,c)\) is a strictly smaller description. (iv) In a still life such as the \(2\times2\) block, each live cell has \(c=3\): by the table its own survival is *not* sensitive to deleting one of the other live cells (the live neighbors are inert) but *is* sensitive to any dead neighbor becoming alive (the 5 dead neighbors are effective); a dead neighbor of the block with \(c=2\) is dead and has effective center plus 6 dead neighbors. So an observed fixed pattern ("all live cells stay live") hides a context in which the effective inputs are mostly the *dead* cells. (v) A single realized Life spacetime can show only values; the table is a rule-level counterfactual statement, not something recoverable from one orbit (cf. F3 §3.6, where Life universality is a literature lead not audited here).

### 3.2 The XOR cycle: complete determinacy, zero orientation

Let \(V=\{1,\dots,n\}\), \(A_i=\{0,1\}\), and impose the binary constraints
\[
x_i\oplus x_{i+1}=b_i\qquad (i\bmod n).
\]
Summing all equations mod 2 gives the solvability condition \(\bigoplus_i b_i=0\). If it is 1, there is no global section, even though every proper subset (a path) is satisfiable and every pairwise projection is full: this is the parity/Tseitin cycle and the minimal pairwise-consistent, globally inconsistent cycle (F4 §2.3; Atserias–Kolaitis 2020 Thm 3, Case 2).

Suppose \(b_i=0\) for all \(i\). Then:

- **Syntactic graph:** the cycle \(C_n\) (degree 2) if written as binary adjacent constraints.
- **Modal support:** exactly two histories, \(0^n\) and \(1^n\).
- **Clamping/determinacy:** clamping any one variable to \(a\) forces every variable to \(a\); so every variable *determines* every other (the determinacy closure of any singleton is \(V\); F4 §2.3).
- **Realized ensemble:** under the uniform distribution on \(\{0^n,1^n\}\), every pair (adjacent or non-adjacent) is perfectly correlated; the realized correlation graph is the complete graph \(K_n\), not \(C_n\).
- **Causal realization:** the identical \(\mathcal C\), identical modal constraints, and identical uniform ensemble are realized by at least three local fabrics:
  1. a **common cause** event \(U\) with \(A_U=\{0,1\}\) and rules \(x_i=U\) for all \(i\);
  2. a **directed chain** \(x_1=U,\ x_i=x_{i-1}\) for \(i=2,\dots,n\);
  3. a **fork** \(U\to x_i\) or a symmetric equality-constraint fabric with no distinguished root.
- **Mechanism interventions separate them, clamping does not.** Under clamping, all three have the same response: setting \(x_i=a\) leaves exactly the history \(a^n\). Under mechanism intervention \(do(x_i:=a)\) in the chain, upstream sites \(x_j\) (\(j<i\)) retain the actual value of \(U\) while downstream sites \(j\ge i\) become \(a\); in the common-cause broadcast model, every \(x_j\neq i\) retains the actual value of \(U\) (only \(x_i\) is forced to \(a\)); in the equality-constraint presentation where the factor at \(i\) is replaced by the constant, the remaining inequality constraints may force all other sites to \(a\) or leave them free depending on how the factor is localized. Thus the **same passive structure has different interventional signatures**, and which signature is "the" effective influence depends on the declared mechanism factorization (Pearl 2003 p. 116; Eberhardt 2013; G3 §3).

*This is the central non-identifiability example for T6*: realized correlations and modal constraints do not determine effective influence or causal orientation; an intervention semantics requires a declared local factorization (the \(\ell\) of DEF-1) and an intervention family. The syntactic cycle \(C_n\) is a compatibility cycle, not a causal cycle (F4 §3.2).

### 3.3 Even parity: pairwise independence with irreducible 3-way determination

On \(V=\{x,y,z\}\), \(A=\{0,1\}\), take the single 3-ary relation
\[
R_{\rm even}=\{000,011,101,110\}\qquad (x\oplus y\oplus z=0).
\]
Then:

- **Syntactic:** one 3-ary hyperedge; primal graph \(K_3\); no binary factorization exists because every pairwise projection is full (F4 §2.4).
- **Rule-level:** all three variables are essential in every context (flipping any one variable changes the output of the parity function; Theorem 2(2)).
- **Clamping/determinacy:** any two variables determine the third; no single variable determines another.
- **Realized ensemble (uniform on the 4 sections):** every pair is uniform on \(\{0,1\}^2\), hence pairwise independent (zero pairwise correlation), while the 3-way parity is perfectly determined. This is the exact dual of a common-cause fork: pairwise statistics are uninformative about the higher-order constraint.
- **Hidden-common-cause alternative:** taking independent uniform bits \(U_1,U_2\) and setting \(X=U_1,\ Y=U_2,\ Z=U_1\oplus U_2\) produces the *same* uniform distribution on \(R_{\rm even}\) (same pairwise independence, same 3-way parity). The observed relation \(R_{\rm even}\) cannot distinguish an irreducible 3-ary constraint from this two-latent-cause realization without further assumptions about the event set and mechanisms (Eberhardt 2013; F4 §2.4, §2.7). Note the variable-set relativity: adding the latent events changes which interventions are definable and can reveal the structure.

---

## 4. Realized correlations versus effective influence

### 4.1 Rule 90: pairwise independence plus a global deterministic constraint

Take a uniform independent initial row on a periodic ring of \(N\) cells (or finite support on \(\mathbb Z\)) and Rule 90. At fixed \(t\ge1\), the value \(x^t_i\) is the parity of a subset \(A_i(t)\subseteq\mathbb Z\) of initial cells given by the binomial-support formula (Theorem 3). Distinct translates \(A_i(t)\) are distinct finite subsets (a finite-support Laurent polynomial cannot be invariant under a nonzero shift), so distinct linear forms are distinct. Over \(\mathbb F_2\) with uniform independent inputs, two nonzero distinct linear forms are pairwise independent. Hence:

- **All distinct same-time events are pairwise independent** at every fixed \(t\ge1\).
- Yet **the global parity is forced**: \(\sum_i x^t_i=0\pmod2\) for every \(t\ge1\) and every history (summing the update rule counts each predecessor twice: \(\sum_i(x_{i-1}+x_{i+1})=2\sum_i x_i=0\)). On a finite ring this is a modal constraint of order \(N\); on \(\mathbb Z\) it says the finite support has even total parity. No pairwise statistic sees it.
- **Causal influence still exists:** \((0,0)\rightsquigarrow(\pm1,1)\) etc.; the local rule has two essential inputs; yet \(x^0_0\) and \(x^2_0\) are *independent* and \(x^0_0\not\rightsquigarrow x^2_0\) (cancellation). So zero realized correlation can coexist with ancestry and with effective influence at other targets, and non-zero (even perfect) realized correlation can coexist with no direct influence (common cause).

This is the precise sense in which "absence of pairwise correlation does not mean absence of causal dependence or constraint" (F2 §3; F4 §2.4).

### 4.2 Markov/faithfulness and Markov equivalence

Consider a finite acyclic structural causal model on variables \(V\) with a distribution \(P\). The **causal Markov condition** says each variable is independent of its non-descendants given its parents; **faithfulness** says all and only the conditional independences true in \(P\) are consequences of d-separation in the causal DAG (Eberhardt 2013, §1; Pearl 2003 pp. 104–107 for the causal/associational distinction). Under causal Markov, faithfulness, acyclicity, and causal sufficiency:

- two DAGs are **observationally (Markov) equivalent** iff they have the same skeleton and the same unshielded colliders (v-structures) (Verma–Pearl theorem, as quoted in Meek 1995 Thm 1; see H1 §5.1);
- the three-variable chain \(X\to Y\to Z\), fork \(X\leftarrow Y\to Z\), and reversed chain \(X\leftarrow Y\leftarrow Z\) are Markov equivalent (only \(X\perp Z\mid Y\)); passive realized correlations cannot orient them (and in general a realized correlation is symmetric, so it cannot by itself orient anything);
- a **single surgical intervention on \(Y\)** distinguishes all three: it makes \(X\perp Y\) in the chain, keeps both \(X\) and \(Z\) dependent on \(Y\) in the fork, and makes \(Y\perp Z\) in the reversed chain (Eberhardt 2013 p. 4; the intervention breaks incoming arrows to \(Y\) as in Pearl 2003 p. 116).

**Interventional equivalence (imported, primary via G3).** For a conservative family \(\mathcal I\) of perfect intervention targets on a finite DAG, Hauser & Bühlmann (2012, Definition 6, Theorem 10) prove \(D_1\sim_{\mathcal I}D_2\) iff for every \(I\in\mathcal I\), the intervened DAGs \(D_1(I),D_2(I)\) have the same skeleton and v-structures; if some \(I\) contains exactly one endpoint of an edge, that edge is \(\mathcal I\)-essential (Corollary 13). Yang, Katcoff & Uhler (2018, Theorem 3.9) give the corresponding characterization for general/soft interventions via the \(\mathcal I\)-DAG, with perfect and general interventions coinciding when the observational experiment \(\emptyset\in\mathcal I\) is included (Corollary 3.12). Thus **interventions refine the observational equivalence class exactly according to which target sets are available**; the realized correlation structure alone identifies only the Markov equivalence class (at best), not the DAG.

**Violations of faithfulness are generic in parity/XOR systems.** In the even parity relation, pairwise independence holds despite every pair being part of a rigid 3-way constraint; in Rule 90, pairwise independence coexists with the global parity constraint and with local influence. Eberhardt's PM3 (§4.3) gives a violation of faithfulness with a single pathway (no cancellation) under a double intervention. Hence "realized correlation reveals effective influence" requires faithfulness (and sufficiency), and faithfulness is not automatic.

### 4.3 Hidden common causes: exhaustive observed experiments may still fail

Eberhardt (2013) gives exact parameterized latent-variable witnesses. Observed variables are \(x,y,z\); latent variables \(u,v\) (binary). Two causal structures differ only in the presence of the edge \(x\to z\): Structure 1 has \(x\to z\) plus \(u\to x,u\to z,v\to y,y\to z\), while Structure 2 has no \(x\to z\) (Eberhardt 2013 Fig. 2, p. 6). Then:

- **PM1 vs. PM2:** the discrete parameterizations in Appendix 2 have *identical passive observational distributions and identical distributions under every single-variable surgical intervention on \(x\), \(y\), or \(z\)*. They differ in the double intervention on \(x\) and \(y\): in PM1, \(x\) and \(z\) remain dependent; in PM2 they become independent (Eberhardt 2013 pp. 9–10, Appendix 2 pp. 17–19).
- **PM3:** a parameterization of Structure 1 that is indistinguishable from PM2 for passive observation, all single interventions, and **all double interventions on the observed variables**; it differs only in the latent structure relative to the enlarged set \(\{x,y,z,u,v\}\). Thus no set of experiments on the observed variables alone can identify the full causal structure (Eberhardt 2013 pp. 12–13). The observed dependence is faithful in most distributions but PM3 violates faithfulness in the double-intervention distribution; even without that, the structural difference is invisible to observed-variable interventions.
- **Worst-case theorem:** assuming only causal Markov, faithfulness, and acyclicity (no causal sufficiency), \(n\) experiments are necessary in the worst case to discover the causal structure among \(n\) variables, with intervention sets of size at least \(n-i\) (Eberhardt 2013 Appendix 1, p. 15).
- **Assumptions trade off against experiments:** with linearity and non-degenerate error distributions, single-variable interventions suffice even without causal sufficiency; special discrete families such as noisy-OR also restore identifiability (Eberhardt 2013 pp. 5, 8–9, reporting Eberhardt et al. 2010 and Hyttinen et al. 2011).

**Local-fabric reading.** In the terminology of T6, a hidden common cause is an event outside the declared event set \(E\) (or outside the observer's accessible subfabric) whose local rule influences two or more observed events. On the observed subfabric, \(G_{\rm syn}\) or a constraint hypergraph may show an edge/cycle or a symmetric correlation, while the enriched fabric shows a fork \(U\to X\), \(U\to Y\). The effective influence relation is only defined relative to the declared factorization and event set; identifiability of the full fabric requires either including \(U\) in \(E\) or restricting the model class enough to exclude PM-type parameterizations. This is the strongest known classical divergence between realized correlation, effective influence, and causal structure.

---

## 5. When the layers agree: characterization

### 5.1 Summary table

| Setting / assumptions | Syntactic vs. essential/effective | Effective vs. ancestry | Realized correlation vs. effective |
|---|---|---|---|
| Single Boolean local rule, fixed scope | \(X=\mathrm{Ess}\) iff every declared variable appears in the ANF (Thm 2(1)) | — (single-step) | — |
| Single Boolean local rule, every context | \(\mathrm{Eff}(x)=X\) for all \(x\) iff \(f\) is parity or complement (Thm 2(2)) | — | — |
| Acyclic deterministic local fabric, finite pasts, all common causes in \(E\) | \(\mathrm{Ess}\subseteq X\); \(\rightsquigarrow\subseteq\preceq\) (Thm 1) | equality can fail by canalization or cancellation; not transitive | correlation is neither necessary nor sufficient (XOR, common cause) |
| Additive CA over \(\mathbb F_2\) | local essential support = ANF support | exact criterion: coefficient \([\Phi(S)^t]_i\bmod2\) (Thm 3) | pairwise independence + global parity (Rule 90); topology-dependent kernel (Rule 150) |
| Acyclic DAG, causal Markov + faithfulness + sufficiency | essential edges = DAG edges (no fictitious inputs) | d-separation = conditional independence; v-structures identifiable | interventions needed to orient; Markov equivalence class characterized by skeleton + v-structures |
| Perfect/soft interventions, conservative family \(\mathcal I\) | — | — | \(\mathcal I\)-equivalence = same skeleton + v-structures in each \(D(I)\) (Hauser–Bühlmann Thm 10; Yang et al. Thm 3.9) |
| Latent common causes, only observed-variable experiments | — | effective influence may be mediated by unobserved events | PM1/PM2/PM3: even exhaustive observed experiments can fail (Eberhardt 2013) |

### 5.2 Seven divergence mechanisms (exact witnesses)

- **D1 Fictitious/padded scope:** Rule 204 (both sides in \(X\), only center essential); Rule 90 center fictitious; any radius-\(r\) padding of a radius-1 rule (F1 C4).
- **D2 Canalization / context-dependence:** Rule 110 at \((0,1,0)\); every canalizing Boolean function at its canalizing context; Life at \((x_c,c)=(0,0),(0,1),(1,0),(1,5)\), etc. (Prop. 2); the local rule's essential set is larger than the context effective set.
- **D3 Algebraic cancellation / non-transitivity:** Rule 90 at \(t=2\) (two paths cancel mod 2); Rule 150 at \(t=2,3\) (side offsets absent despite local parity); in general composition of deterministic rules can erase an ancestor's variation.
- **D4 Common cause / latent confounder:** XOR cycle realized by broadcast vs. chain vs. fork; Eberhardt PM1/PM2/PM3; any fork \(U\to X,U\to Y\) producing realized correlation without direct influence between \(X\) and \(Y\).
- **D5 Unfaithfulness (pairwise independence from higher-order constraints):** even parity on 3 bits (pairwise independent, any two determine the third); Rule 90 same-time pairwise independence with global parity; XOR gates in causal discovery.
- **D6 Global/topological realized structure with fixed local rule:** Rule 150 on \(N=3\) (2-dimensional kernel, collapse to uniform outputs) vs. \(N=4\) (reversible) vs. \(N=2\) (identity); Rule 90 always non-injective on rings (MOW 1984; F2 §2).
- **D7 Insufficient intervention family:** single-variable interventions cannot separate PM1 and PM2; interventions on observed variables cannot separate PM2 and PM3; orientation of the chain/fork/chain triad requires intervention; any intervention architecture that cannot target enough events leaves an equivalence class (Eberhardt 2013; Hauser–Bühlmann 2012).

### 5.3 Necessary and sufficient agreement criteria (summary)

Within the declared finite acyclic deterministic setting:

1. **Syntactic = essential at the rule level** iff every declared port is non-fictitious (ANF support = \(X\); Thm 2(1)).
2. **Essential = effective in every context** (Boolean, all ports) iff the rule is parity or its complement (Thm 2(2)); for finite alphabets the analogous condition is that each coordinate section \(x_i\mapsto f\) is a permutation of the alphabet (Latin hypercube), which is necessary and sufficient for every coordinate to be effective in every context.
3. **Effective = ancestry** holds only under additional conditions that exclude canalization and cancellation. It is not implied by local parity alone (Rule 150 at \(t=2,3\)); it holds for a unique-path ancestry with parity-like steps, and for additive CA exactly when the relevant \(\Phi(S)^t\) coefficient is \(1\). No general coordinate-free sufficient condition is known in this timebox; Theorem 3 gives exact criteria for the additive family.
4. **Realized correlation = effective influence** holds at best under causal Markov + faithfulness + causal sufficiency + acyclicity + a rich enough intervention family; the Markov condition gives dependence from influence only with faithfulness, and faithfulness is violated by parity/XOR and cancellation; even with faithfulness, passive correlations cannot orient edges (Markov equivalence), and with latent variables no finite observed intervention family may suffice (Eberhardt).

---

## 6. What is intrinsic to the local fabric? (Non-identifiability propositions)

**[PROP-3 The realization set \(\mathcal C\) does not determine an intervention semantics.]** There exist two local fabrics \(\mathfrak F_1,\mathfrak F_2\) with the same event set, the same modal support \(\mathcal C\), and the same uniform ensemble on \(\mathcal C\), whose mechanism-intervention response profiles (under a canonical intervention architecture targeting single events) differ.

*Proof.* Take the XOR cycle of §3.2 with \(n\ge3\), \(b_i=0\): \(\mathcal C=\{0^n,1^n\}\). \(\mathfrak F_1\) is the broadcast/common-cause fabric: one root event \(U\) with \(A_U=\{0,1\}\) and rules \(x_i=U\) for all \(i\) (and \(U\) unconstrained/exogenous; if \(U\notin E\) it is a latent common cause). \(\mathfrak F_2\) is the directed chain \(x_1=U,\ x_i=x_{i-1}\). Under mechanism interventions at an observed site \(x_i\): in \(\mathfrak F_1\) (with \(U\) latent/exogenous) forcing \(x_i=a\) leaves the other \(x_j=U\) unchanged and free; in \(\mathfrak F_2\), forcing \(x_i=a\) leaves upstream \(x_j\) (\(j<i\)) at \(U\) and forces downstream \(x_j\) (\(j\ge i\)) to \(a\). Both have identical passive support and identical uniform ensemble. \(\square\)

*Remark.* The same point holds with \(R_{\rm even}\) vs. its 2-latent-bit realization (distributional identity), and with the Markov-equivalent chain/fork/reversed chain (identical CI structure, different single-intervention responses; Eberhardt p. 4). The moral is not that "anything goes": once a local factorization \(\ell\) and intervention family \(\mathfrak I\) are declared, the response profile is well defined and isomorphism-invariant (Prop. 1); but the raw observable \(\mathcal C\) (or a correlation table) is insufficient.

**[PROP-4 Intervention-semantics variants give different identifiability classes.]** Clamping and mechanism replacement can disagree on whether a variable is effectively influential:
- In the XOR cycle, clamping \(x_i=a\) forces all sites to \(a\) in every causal realization; mechanism replacement at \(x_i\) in the broadcast model affects only \(x_i\), whereas in the chain it affects only descendants. Hence \(\mathrm{clamp}(x_i:=a)\) and \(\mathrm{do}(x_i:=a)\) give different response sets for the same \(\mathcal C\) and the same local factorization (broadcast vs. chain).
- In a 3-ary parity constraint \(R_{\rm even}\), clamping two variables determines the third; mechanism replacement of the single factor at one event removes the whole constraint, leaving the other two free, whereas a directed three-variable SCM realization \(X\to Y\to Z\) with parity hidden has different downstream-only responses.
This proposition is the local-fabric analogue of Pearl's distinction between intervention and conditioning (Pearl 2003 pp. 104–107, 116) and of G3 §1.3's probe-vs-surgical distinction.

**[PROP-5 Interventional identifiability (imported).]** Within finite DAGs and a conservative intervention family \(\mathcal I\), two structures are \(\mathcal I\)-equivalent iff for all \(I\in\mathcal I\) the intervened DAGs have the same skeleton and v-structures (Hauser & Bühlmann 2012, Thm 10); with general/soft interventions the \(\mathcal I\)-DAG criterion applies and perfect/general agree when \(\emptyset\in\mathcal I\) (Yang, Katcoff & Uhler 2018, Thm 3.9, Cor. 3.12). Without causal sufficiency, no family of experiments on the observed variables alone separates PM2 from PM3 (Eberhardt 2013, pp. 12–13). These are the exact positive and negative boundaries for the "effective influence identifies causal structure" program.

---

## 7. Infinite, locally finite, and non-classical boundaries

1. **Infinite variable sets and minimal causes.** Halpern & Pearl's actual-cause definition (Def. 3.1) assumes finitely many endogenous variables \(V\); they show that minimality (AC3) fails for infinitely many variables. Example A.4 (arXiv:cs/0011012v3, pp. 36–37): \(V=\{X_0,X_1,\ldots,Y\}\) with \(Y=1\) iff infinitely many \(X_i=1\); in the all-ones context, every finite conjunction of \(X_i\)'s fails AC2(b) or minimality, and they propose AC3′ ("if any strict subset satisfies AC1 and AC2, then some strict subset does") so that infinite conjunctions can be causes. A locally finite or infinite causal fabric therefore requires either finite supports/compactness or an explicit AC3′-style minimality convention; the finite-layer results of §2–§3 do not automatically apply to infinite cause sets.
2. **Coordinate-free causal cones via antecedent codynamics.** Arrighi & Dowek (2013, Def. 8) define, for a graph dynamics \(F\), the antecedent codynamics
\[
a(v'):=\{v:\forall G,\ [v'\in F(G)\Rightarrow v\in G]\},
\]
and define \(F\) to be **causal** iff there are radius \(r\) and bound \(b\) such that \(v'\in F(G)\) depends only on the radius-\(r\) disk around each \(v\in a(v')\) (uniform continuity) and each \(v\) produces at most \(b\) output vertices (boundedness) (Def. 9; Lemma 1). This is a fully coordinate-free, isomorphism-covariant (conjugacy + freshness) notion, and Theorem 1 of that paper characterizes it as equivalent to a local-rule construction. However, \(a(v')\) is a **universal support/presence** relation quantifying over all input graphs, not a variation-based counterfactual: an input vertex whose presence is needed to host the output but whose *value* is ignored can be in \(a(v')\), while an input whose value matters in one context but can be absent in another need not be. It is thus closest to the syntactic/ancestral layer, and it does not by itself separate context-dependent effective influence or realized correlations. The T6 definitions can be seen as adding a value-intervention layer on top of such a causal-cone layer.
3. **Non-classical / indefinite-order boundary.** If the local operational theory is probabilistic or quantum and the fabric is represented by a sheaf/process structure with possibly empty global sections, effective influence need not factor through a single definite causal order. Contextuality is failure of a global section (Abramsky–Brandenburger 2011; F4 §2.7), and process matrices admit correlations with no definite global causal order (Oreshkov–Costa–Brukner 2012, abstract, via F4 §2.7). The T6 definitions are explicitly for a classical-definite local fabric with a declared factorization; extending them to presheaf/process ontologies is open and is not claimed here.

---

## 8. Prior literature and evidence status

**Primary sources read in this session (with locators).**

1. J. Pearl, "Statistics and Causal Inference: A Review," *Test* **12**(2) (2003), 101–165. Read pp. 101–120 (PDF pp. 1–20): causal vs. associational distinction p. 105; structural equations autonomy/invariance p. 115; `do(x)` equation-replacement definition p. 116; truncated factorization Corollary 3.1 pp. 117–118; multi-intervention factorization pp. 119–120. URL: https://people.csail.mit.edu/tdanford/discovering-causal-graphs-papers/pearl-causality-review.pdf
2. J. Y. Halpern and J. Pearl, "Causes and Explanations: A Structural-Model Approach. Part I: Causes," *British Journal for the Philosophy of Science* **56**(4) (2005), 843–887; arXiv:cs/0011012v3 (7 Nov 2005). Read: causal models/submodels pp. 4–6 (PDF); Definition 3.1 (AC1–AC3) p. 10; contingencies and AC2′/Proposition A.1 (Appendix A); non-transitivity statement p. 1; infinite-variable Example A.4 and AC3′ pp. 36–37; nonrecursive extension pp. 37–38. URL: https://arxiv.org/abs/cs/0011012
3. F. Eberhardt, "Experimental Indistinguishability of Causal Structures," *Philosophy of Science* **80**(5) (2013), 684–696. Read entire author PDF (22 pp.): Markov/faithfulness/causal sufficiency §1 pp. 2–4; chain/fork/chain triad and single intervention on \(Y\) p. 4; latent structures Fig. 2 pp. 5–7; PM1/PM2 and double intervention pp. 9–10; PM3 and exhaustive observed-variable experiments pp. 12–13; worst-case \(n\)-experiment theorem Appendix 1 p. 15; PM1/PM2 parameterizations Appendix 2 pp. 17–19. URL: https://www.its.caltech.edu/~fehardt/papers/Eberhardt2013a.pdf
4. K. J. Friston, "Functional and Effective Connectivity: A Review," *Brain Connectivity* **1**(1) (2011), 13–36. Read pp. 13–18 (PDF pp. 1–6): functional connectivity = statistical dependencies among remote neurophysiological events (p. 14); effective connectivity = influence one system exerts over another, model-dependent, directed causal influence (pp. 14–15); structural connectivity as permissive prior constraints (p. 16). URL: https://www.fil.ion.ucl.ac.uk/~karl/Functional%20and%20Effective%20Connectivity%20A%20Review.pdf
5. I. Shmulevich and S. A. Kauffman, "Activities and Sensitivities in Boolean Network Models," *Physical Review Letters* **93** (2004), 048701. Read PMC full text: Boolean derivative Eq. (1); activity \(\alpha_j^f\) Eq. (2); sensitivity \(s_f(x)\) and average sensitivity Eqs. (3)–(4); fictitious variables; canalizing functions and expected activities. URL: https://pmc.ncbi.nlm.nih.gov/articles/PMC1490311/
6. A. Gates, R. Wang, R. B. Correia, and L. M. Rocha, "The effective graph reveals redundancy, canalization, and control pathways in biochemical regulation and signaling," *PNAS* **118** (2021), e2022598118; DOI 10.1073/pnas.2022598118. Read PMC text: interaction graph vs. effective graph; canalization via wild-card/prime-implicant schemata; input redundancy \(k_r\) Eq. (1), effective connectivity \(k_e\) Eq. (2), edge redundancy \(r_{ji}\) Eq. (3), edge effectiveness \(e_{ji}=1-r_{ji}\) Eq. (4); conditional effective graph under fixed variables. URL: https://pmc.ncbi.nlm.nih.gov/articles/PMC8000424/
7. P. Arrighi and G. Dowek, "Causal Graph Dynamics," *Information and Computation* **223** (2013), 78–93; arXiv:1202.1098v3. Read: graphs/isomorphism/Dynamics Definitions 1–5; causal dynamics Def. 8 (antecedent codynamics) and Def. 9 (causality: uniform continuity + boundedness), Lemma 1; localizable dynamics Defs. 10–15; statement in the introduction of Theorem 1 (causality = local-rule construction), Theorem 2 (composition), Theorem 3 (continuity), Theorem 4 (inversion). URL: https://arxiv.org/abs/1202.1098

**Secondary / imported locators (not re-read from primary in this timebox).**

- O. Martin, A. M. Odlyzko and S. Wolfram, "Algebraic Properties of Cellular Automata," *Comm. Math. Phys.* **93** (1984), 219–258: §§2–4, Theorems 3.1–3.2, 3.4, 4.2, Lemma 4.4, pp. 223–247 — as read and located in F2.
- A. Hauser and P. Bühlmann, "Characterization and greedy learning of interventional Markov equivalence classes of directed acyclic graphs," *JMLR* **13** (2012), 2409–2464: Def. 6, Thm 10, Cor. 13, Def. 11 — as read and located in G3.
- K. Yang, A. Katcoff and C. Uhler, "Characterizing and learning equivalence classes of causal DAGs under interventions," arXiv:1802.06310v3: Def. 3.4, Thm 3.9, Cor. 3.12, Thm 3.14 — as read and located in G3.
- S. Abramsky and A. Brandenburger, "The Sheaf-Theoretic Structure of Non-Locality and Contextuality," *New J. Phys.* **13** (2011) 113036: §3, Thm 8.1 — via F4 §2.7.
- O. Oreshkov, F. Costa and Č. Brukner, "Quantum correlations with no causal order," *Nature Communications* **3** (2012) 1092: abstract — via F4 §2.7.
- G. Winskel, "Event Structures," LNCS 255 (1987), 325–392: Defs. 1.1.1–1.1.2, 1.2.1, 1.2.5 — via F4 §2.6.
- Internal: F1 (rule/neighborhood/dimension reconstruction; three-layer mention §1), F2 (additive CA, exact coefficients, layer separations), F3 (Rule 110 context dependence, Rule 54, asynchronous CA, abelian networks), F4 (direct local fabrics, determinacy closure, XOR cycle, even parity, hidden seed), H1 (influence–ancestry Lemma 1, realization classes), D4 (operational metrics/interventions), G3 (intervention reconstruction, Markov/interventional equivalence, probe vs. surgical), `CANDIDATE_FOUNDATIONS_WAVE1.md` (D1–D14, A0–A6).

**Novelty qualification.** None of the constituent mechanisms is claimed as new: `do`-interventions and structural equations are Pearl's; actual/contrastive causation under contingencies is Halpern–Pearl's; Boolean derivatives/activities are Shmulevich–Kaufman's; the weighted effective graph is Gates et al.'s; functional/effective/structural connectivity is Friston's; antecedent codynamics and causal graph dynamics are Arrighi–Dowek's; Markov/interventional equivalence is Hauser–Bühlmann/Yang et al.'s; latent non-identifiability is Eberhardt's; the additive-CA coefficients and Rule 90/150/Life computations are elementary and partly recorded in Wave-1 F2/F3/F4. The T6 contribution is the coordinate-free local-fabric formulation (DEF-1–DEF-8), the separation theorem (Thm 1), the Boolean ANF/parity uniqueness characterization (Thm 2), the additive-CA influence theorem (Thm 3), the Life and XOR-cycle layer profiles (Prop. 2–4), and the explicit statement that \(\mathcal C\) alone does not determine an intervention semantics (Prop. 3).

---

## 9. Residual risks and open problems

1. **Classical-definite restriction.** Everything here assumes a definite event set with local factorizations; sheaf/contextual and process-matrix fabrics with empty global sections or indefinite order are outside the proofs (§7.3).
2. **Finite/acyclic restriction.** Theorem 1 assumes acyclicity and finite pasts; feedback/cyclic local mechanisms (nonrecursive structural equations) require fixed-point semantics or the nonrecursive extensions sketched in Halpern & Pearl Appendix A.4, and infinite cause sets require AC3′ (§7.1).
3. **Relational/stochastic extension.** DEF-7 defines influence by nonempty feasible-value-set comparison; a full theory of stochastic interventions (post-intervention distributions, stochastic dominance, probability of causation) is not developed. Pearl's truncated factorization (Pearl 2003 Cor. 3.1) and Eberhardt's PM examples cover the probabilistic acyclic case but not general locally finite fabrics.
4. **No general nonlinear exact criterion.** Theorem 3 is exact for additive CA; for general nonlinear rules, ancestry is only necessary and effective influence can fail by arbitrary canalization/cancellation. A coordinate-free algebraic/combinatorial criterion for nonlinear local fabrics remains open.
5. **Intervention semantics requires factorization.** This is a result (Prop. 3), not a defect, but it means "the effective causal graph of a fabric" is only well-defined after declaring the local mechanisms and the intervention architecture. No canonical factorization is known for arbitrary relational fabrics; the fairness of comparing fabrics with different factorizations is open.
6. **Secondary citations.** Some interventional-equivalence theorems and CA algebra results are cited from Wave-1 reports (F2, G3) rather than re-read from primary PDFs in this timebox; their primary locators are recorded in §8. The Gates et al. effective graph is a rule-level average over truth-table contexts, not an event-level spacetime intervention; it must not be conflated with DEF-7.
7. **Life claims.** The Life table is a hand-derived single-flip table for the standard B3/S23 rule; glider/Life universality is not audited here and is only mentioned as a literature lead (F3 §3.6).
8. **Empirical/Lean validation.** This is a desk report; no Lean formalization was run. The additive-CA supports (Rule 90 for \(t=1\ldots4\), Rule 150 for \(t=1\ldots3\)), the Rule 110 contexts, and the Life single-flip table (Prop. 2) were checked by a short Python enumeration after drafting; the script is not part of the repository and no file besides this report was changed. A Lean formalization of Theorem 1 and the Life/XOR profiles would be a cheap Wave-2 validation task.

---

## 10. Quick-reference conclusions

- **Syntactic dependency** is the declared scope/incidence graph; it is presentation-relative and can be padded at will (Rule 204; any radius-\(r\) rewriting).
- **Essential rule-level dependence** is the ANF support / nonvanishing Boolean derivative; for Boolean rules, every declared input is effective in every context iff the rule is parity or complement (Theorem 2).
- **Effective influence** is interventional/counterfactual variation; it is event/context-relative, not transitive (Rule 90 at \(t=2\)), and under local causality always implies ancestry (Theorem 1).
- **Realized correlation** is an ensemble/modal property; it can be absent despite influence (XOR/parity, Rule 90 pairwise independence) and present without direct influence (common cause); it cannot orient (Markov equivalence).
- **Intervention semantics is intrinsic to a local fabric with a declared factorization and intervention family, not to the raw set of histories \(\mathcal C\)** (Prop. 3; XOR cycle broadcast vs. chain). Mechanism replacement, clamping, and probe interventions are distinct and can yield different identifiability classes (Prop. 4).
- **Hidden common causes** show the boundary of observed-variable identifiability: PM1/PM2 require double interventions; PM3 is indistinguishable from PM2 under all observed-variable experiments (Eberhardt 2013). Additional assumptions (linearity, noisy-OR, or including latent events in the fabric) trade off against intervention richness.
