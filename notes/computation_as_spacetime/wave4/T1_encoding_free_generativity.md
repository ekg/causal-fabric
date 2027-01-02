# Wave-4 T1 — Encoding-Free Generativity: A Density No-Go and the Maximal Noncomputable Predicate \(\mathrm{NGA}\)

*Research-worker note, Wave 4. Strict 18-minute timebox. Read `DIRECTION.md`, `COMPUTATION_AS_SPACETIME_PROGRAM.md`, `WAVE4_BRIEF.md`, Wave-3 `T1_generativity_obstruction.md`, `T2_conflict_generativity.md`, `SYNTHESIS_WAVE3.md`, and Wave-2 `T1_generativity_predicate.md` (pp. 1–5 plus T1 theorems as recorded there). Only this file created; no other edits; no commit; no staged files.*

**Evidence tags.** **[P]** primary text fetched/read this pass (quotes/pages verified); **[P-abs]** primary HTML abstract/relevant sections fetched this pass; **[W3]** result recorded in a Wave-3 note read this pass, not re-fetched; **[S]** search-result/snippet only; **[D]** definition, theorem, proof or counterexample of this note; **[OPEN]** unresolved.

---

## 0. Orientation record (per `AGENTS.md` / `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** The Wave-3 leak is explicit: `GA` excludes the preprogrammed tower W7 only by paying in a declared computable encoding \(e\) and an asymptotic Kolmogorov rate; `CG`/`UA` are encoding-free but W7/W5 pass; `OED^O` is observer-relative but W7 can pass. Wave-4 asks whether *generativity*—continued construction of genuinely new operational organization—can be formulated **without a supplied type encoding** or whether every computable two-sided predicate is defeated by recoding, gadget inflation, or preprogrammed towers. This note answers: (i) a sharp **density no-go** shows no finitely positively witnessed (open) trace predicate can exclude preprogrammed towers, hence no clopen/decidable two-sided predicate can both admit a trace and exclude preprogramming; (ii) the **unique maximal** encoding-free trace predicate excluding all preprogrammed towers is \(\mathrm{NGA}\): existence of a progressive chain whose sequence of operational types is **not effectively generable**; (iii) \(\mathrm{NGA}\) is strictly weaker than \(\mathrm{GA}\), is invariant under effective recodings (acceptable numberings), and is maximally *non-effective*: neither it nor its negation has a finite certificate.
2. **Alternatives tested.** (a) Encoding-free structural predicates `CG`/`UA`/`CBG`: exclude W0–W4, W6 but admit W5/W7. (b) Encoding-relative algorithmic predicate `GA`: excludes W7/W5 but needs a declared computable encoding \(e\) and universal machine; any finite-horizon `GA_N` is open and is satisfied by a preprogrammed tower. (c) Observer-relative `OED^O`: needs observer model, access, loss; verdict on W7 flips with observer knowledge/bound; not a fabric-level predicate. (d) Literal full-recoding invariance (arbitrary bijections of the type universe): trivializes every predicate on progressive traces. (e) **\(\mathrm{NGA}\)** (this note): encoding-free modulo acceptable numbering, excludes W7, admits W8, but is non-computable and has no finite witness either way.
3. **Advance / boundary / failure.** Advance: exact topological no-go (Theorem 1), recoding boundary (Theorem 2), gadget/finite-prefix corollary (Theorem 3), maximality of \(\mathrm{NGA}\) (Theorem 4), and exact \(\mathrm{NGA}\) vs \(\mathrm{GA}\)/`OED^O`/`CG`/`CBG` comparison. Boundary: preprogrammed towers are dense in the trace space; the noncomputable traces are comeager but have empty interior; \(\mathrm{GA}\Rightarrow\mathrm{NGA}\) and the converse fails on noncomputable \(K\)-trivial traces (literature-snippet level). Failure would be any claim of a computable two-sided encoding-free predicate, or any claim that \(\mathrm{NGA}\) is a finite test/certificate.
4. **Avoiding proxy progress.** No theorem count, table row, or Python check counts as progress. The load-bearing content is the single density fact (Lemma 1) and its four consequences: (a) open predicates meet preprogrammed towers; (b) clopen/index-decidable two-sided predicates fail; (c) \(\mathrm{NGA}\) is maximal among W7-excluding trace predicates; (d) the trichotomy among encoding-freeness, W7-exclusion, and effective two-sided testability.
5. **Unresolved / redirection.** \(\mathrm{NGA}\) is defined only for fabrics whose operational types have an effective presentation; an intrinsic predicate over non-effective semantic types is not supplied. No conflict-robust/indefinite-order process-level \(\mathrm{NGA}\) theorem is claimed (only the branch/section definitions and their inherited limits). Whether the density no-go transfers to general fabric predicates (not trace-determined) is stated with exact hypotheses and one open extension. No geometry or physical lift is claimed.

---

## 1. Formal setting and exact hypotheses

We inherit the classical-definite carrier of Wave-2 T1 / Wave-3 T1.

**D1 (Fabric, chain, trace).** A causal fabric is a stable labelled event structure \(\mathcal F=(E,\mathrm{Con},\vdash,\lambda)\); configurations are consistent secured sets; modules and operational type \(\tau(M)\) are as in Wave-2 T1 Defs. 1–2. A **progressive chain** is a sequence \(\mathcal A=(A_0,A_1,\ldots)\) with \(A_i\sqsubset A_{i+1}\) (strict constructional extension, Wave-2 T1 Def. 4) and pairwise distinct operational types. Its **trace** is
\[
t(\mathcal F,\mathcal A)=(\tau(A_0),\tau(A_1),\ldots)\in\mathcal U^{\mathbb N},
\]
where \(\mathcal U\) is the set of operational types under the declared intervention semantics. Let \(\mathcal U_{\mathrm{eff}}\subseteq\mathcal U\) be the subset of types having a finite syntactic presentation in a declared effective interface syntax (e.g. finite port sets over a finite local alphabet, with the behavior relation as a finite table; more generally any effective presentation up to \(\equiv\)). Let
\[
\mathcal T_{\mathrm{prog}}:=\{t\in\mathcal U_{\mathrm{eff}}^{\mathbb N}: t_i\neq t_j\ \text{for all }i\neq j\}.
\]
Give \(\mathcal U_{\mathrm{eff}}\) the discrete topology and \(\mathcal T_{\mathrm{prog}}\) the subspace product topology. A basic open set (cylinder) is \([s]=\{t\in\mathcal T_{\mathrm{prog}}: s\prec t\}\) for a finite progressive prefix \(s\). For \(t\in\mathcal T_{\mathrm{prog}}\), write \(t\!\upharpoonright\!N=(t_0,\ldots,t_{N-1})\).

**D2 (Effective generability; computable trace).** Fix an acceptable numbering \(\nu:\mathbb N\twoheadrightarrow\mathcal U_{\mathrm{eff}}\) (any two acceptable numberings are related by computable bijections; Rogers). A trace \(t\in\mathcal T_{\mathrm{prog}}\) is **computable** (equivalently **effectively generable**) if there is a total computable \(f:\mathbb N\to\mathbb N\) with \(\nu(f(n))=t_n\) for all \(n\). Let \(\mathcal C\subseteq\mathcal T_{\mathrm{prog}}\) be the set of computable traces.

**D3 (Finite presentation / preprogrammed tower).** A finite presentation is a finite program \(\pi\) that computes a pointed fabric together with a designated progressive chain and, stage by stage, finite syntactic presentations of its operational types; its trace is \(\mathrm{tr}(\pi)\in\mathcal C\). The **preprogrammed tower** \(W7(\pi)\) hardwires the trace of \(\pi\) stage by stage (for any \(\pi\), this is a hand-checked event-structure schema with finitely many construction and interface events per stage). Conversely every \(t\in\mathcal C\) is realized by a preprogrammed tower \(W7(f)\), with finite seed a program for \(f\). *Calibration:* "preprogrammed tower" here includes **every finitely presentable pointed fabric with a designated progressive chain**, not only the Wave-2 W7 schema; this is the natural closure of W7 under the Wave-3 observation that any finite program hardwires its trace.

**D4 (Trace predicate; finite-witness classes).** A **trace predicate** is a subset \(P\subseteq\mathcal T_{\mathrm{prog}}\). It is
- **open (finitely positively witnessed)** if for every \(t\in P\) there is \(N\) with \([t\!\upharpoonright\!N]\subseteq P\);
- **closed (finitely negatively witnessed)** if \(\mathcal T_{\mathrm{prog}}\setminus P\) is open;
- **clopen (two-sided finitely witnessed)** if both open and closed;
- **index-decidable** if there is a total computable \(P^\#\) on codes of finite presentations with \(P^\#(\pi)=1\iff\mathrm{tr}(\pi)\in P\) (well-defined when \(P\) depends only on the trace).

**D5 (Effective recoding).** An **effective recoding** is a computable bijection \(\rho:\mathcal U_{\mathrm{eff}}\to\mathcal U_{\mathrm{eff}}\) with computable inverse. It induces the coordinatewise homeomorphism \(\hat\rho(t)_n=\rho(t_n)\).

**D6 (Encoding-free, precise reading).** A trace predicate \(P\) is **encoding-free relative to acceptable numberings** if it is invariant under every effective recoding \(\hat\rho\) and under effective translation between acceptable numberings. It is **hyper-invariant** if invariant under *all* coordinatewise bijections \(\rho\) of \(\mathcal U_{\mathrm{eff}}\), computable or not.

**Exact hypotheses used (named per theorem).**
- **(H1)** Classical-definite carrier (event structures, configurations; D1 of Wave-3 T1) or the trace quotient explicitly stated.
- **(H2)** Progressive chain: strict constructional extension with pairwise distinct operational types (Wave-2 T1 Def. 4); without it a 2-cycle inflates chain length.
- **(H3)** Operational types are effectively presentable in a declared effective interface syntax; \(\mathcal U_{\mathrm{eff}}\) is countably infinite when arbitrary-length progressive chains exist. If \(\mathcal U_{\mathrm{eff}}\) is finite, Wave-2 T1 Theorem 1 bounds chain length by \(2^{N_m^2}\) and no infinite chain exists.
- **(H4)** \(\mathcal C\) is defined relative to an acceptable numbering \(\nu\); results are invariant under effective recoding (Theorem 2).
- **(H5)** "Two-sided" is read either as clopen (finite certificates both ways) or as index-decidable on finite presentations; both readings are handled in Theorem 1.
- **(H6)** No observer model, predictor, loss, prior, or probability measure is used in \(P\), \(\mathcal C\), or \(\mathrm{NGA}\).
- **(H7)** \(\mathrm{NGA}\) is declared only on fabrics whose chain types lie in \(\mathcal U_{\mathrm{eff}}\) (otherwise the notion of a program enumerating the types is undefined; this is a declared domain, not an encoding choice).

---

## 2. The positive candidate: \(\mathrm{NGA}\)

**D7 (Noncomputable generativity).** A fabric \(\mathcal F\) has **noncomputable generativity** \(\mathrm{NGA}\) if there is a configuration \(x\) containing an infinite progressive chain \(\mathcal A\) whose trace \(t(\mathcal F,\mathcal A)\) is not computable:
\[
\mathrm{NGA}(\mathcal F)\iff \exists x\ \exists\mathcal A\subseteq x\ \bigl[\mathcal A\text{ infinite progressive}\ \land\ \nexists\text{ total computable }f:\mathbb N\to\mathbb N\ \forall n\ \nu(f(n))=\tau(A_n)\bigr].
\]
Equivalently: no finite program enumerates a finite presentation of the stage types in order (up to the declared operational equivalence).

**Variant for branching (`NGA_B`).** Replace "there is a configuration \(x\) with an infinite chain" by "there is a nonempty directed lower ideal \(I\) of configurations and a coherent progressive chain whose stage types over \(I\) are not effectively generable" (the Wave-3 `CBG` quantifier with the computability condition). This is the natural branch-limit analogue; W6 (conflict-branch antichain) still fails because every branch is finite.

**Variant for contextual fabrics (`NGA_Γ`, conditional).** If \(\Gamma(\mathcal T_n)\neq\varnothing\) for every \(n\) (global sections of the construction-type presheaf exist), let \(t^\Gamma\) be the compatible family of stage-type traces determined by a global section; say \(\mathrm{NGA}_\Gamma\) holds for a section family if the resulting type trace is not effectively generable uniformly. If \(\Gamma(E)=\varnothing\), Wave-3 T2 Theorem 2 blocks every global section; only context-local analogues are definable and no global \(\mathrm{NGA}_\Gamma\) is claimed. *This is a declaration, not a theorem.*

### 2.1 Basic properties of \(\mathrm{NGA}\)

**Proposition 2.1 (encoding-freeness).** Under (H3)–(H4), \(\mathrm{NGA}\) is invariant under every effective recoding and every change of acceptable numbering. *Proof.* If \(\nu(f(n))=t_n\) and \(\rho\) is a computable bijection with computable inverse, then \(\nu'(\rho(f(n)))=\rho(t_n)\) for an acceptable \(\nu'\); conversely apply \(\rho^{-1}\). Thus \(t\) is computable iff \(\rho(t)\) is, coordinatewise. \(\square\)

**Proposition 2.2 (exclusion list).** Under (H1)–(H4), \(\mathrm{NGA}\) is false on W0–W7 (Wave-2 T1 table), true on the oracle tower W8 of Wave-3 T1 Theorem 3, and false on all finite presentations.
*Proof.* W0 periodic, W2/W4 constant or repeating types, W1/W3 no progressive chain, W5 parity trace and W6 finite-branch traces and W7 preprogrammed traces are computable by construction. W8: the type \(\tau(A_n)\) carries the prefix \(\xi\!\upharpoonright\!(n+1)\) on its interface; a program enumerating \(\tau(A_n)\) computes \(\xi\), contradicting \(K(\xi\!\upharpoonright\!m)\ge m-O(1)\). Finite presentations: their traces are computable by D3. \(\square\)

**Proposition 2.3 (\(\mathrm{GA}\Rightarrow\mathrm{NGA}\), for effective types).** Assume GA holds for a computable encoding \(e\) (Wave-3 T1 D5–D6) on a chain with types in \(\mathcal U_{\mathrm{eff}}\). Then that chain's trace is not computable; hence \(\mathrm{NGA}\) holds. *Proof.* If the trace were computable, then \(T_n=e(\tau(A_0))\#\cdots\#e(\tau(A_n))\) would be computable uniformly from \(n\), so \(K(T_n)\le K(n)+O(1)\le 2\log n+O(1)\) and \(\iota=\liminf K(T_n)/n=0\), contradicting \(\iota>0\). \(\square\)

**Proposition 2.4 (strictness of the implication; qualified).** \(\mathrm{NGA}\not\Rightarrow\mathrm{GA}\). *Construction sketch.* Replace the incompressible stream \(\xi\) in W8 by a noncomputable \(K\)-trivial sequence \(X\) satisfying \(K(X\!\upharpoonright\!n)\le K(n)+O(1)\) for all \(n\); noncomputable \(K\)-trivial sets exist (Solovay; recorded in Nies 2004 **[S]**). Then the prefix tower has \(\mathrm{NGA}\) (the trace computes \(X\)) but \(K(T_n)\le K(n)+O(1)\), so its innovation rate is \(0\) and \(\mathrm{GA}\) fails. *Qualification:* the \(K\)-trivial existence fact was seen only at search-snippet level this pass; the strictness is not load-bearing for Theorem 1 and could be re-verified or omitted. \(\square\)

**Proposition 2.5 (no finite witness in either direction).** Every cylinder \([s]\subseteq\mathcal T_{\mathrm{prog}}\) contains a computable trace and a noncomputable trace. Hence neither \(\mathrm{NGA}\) nor its complement is open: \(\mathrm{NGA}\) has empty interior (no finite positive certificate) and is not closed (no finite negative certificate). Moreover \(\mathcal C\) is countable and dense, hence meager; \(\mathrm{NGA}\) is comeager.
*Proof.* Given a finite progressive prefix \(s=(t_0,\ldots,t_{N-1})\) of effective types, let \(u_0,u_1,\ldots\) be a computable enumeration of pairwise distinct effective types not among \(\{t_0,\ldots,t_{N-1}\}\) (possible by H3; skip finitely many codes). Set \(t_{N+j}=u_j\): this is computable and extensions are progressive, so \(t\in\mathcal C\cap[s]\). For a noncomputable point, encode a noncomputable binary sequence into fresh type codes and interleave with a computable enumeration to diagonalize the prefix. Thus both sets meet every cylinder; \(\mathcal C\) is dense, so the complement has empty interior; \(\mathcal C\) is countable, so it is a countable union of closed singletons, meager in the Baire space \(\mathcal T_{\mathrm{prog}}\); its complement is comeager. \(\square\)

**Corollary 2.6 (\(\mathrm{NGA}\) is not two-sided).** \(\mathrm{NGA}\) is not index-decidable and has neither an open positive nor an open negative presentation; no finite observation can confirm or refute it. This is the exact price of encoding-freeness plus W7-exclusion.

---

## 3. The no-go theorems

### Lemma 1 (density of preprogrammed towers)

Under (H3), \(\mathcal C\) is dense in \(\mathcal T_{\mathrm{prog}}\): every nonempty basic open cylinder \([s]\) contains a computable trace. Equivalently, every finite progressive type prefix is extended by a preprogrammed tower. *Proof.* Immediate from Proposition 2.5 (first part). \(\square\)

### Theorem 1 (finite-witness / preprogrammed-tower no-go)

Assume (H1)–(H5). Let \(P\subseteq\mathcal T_{\mathrm{prog}}\) be a trace predicate. Then:
1. **(Open form.)** If \(P\) is open and \(P\cap\mathcal C=\varnothing\) (excludes every preprogrammed tower), then \(P=\varnothing\). Equivalently, every nonempty finitely positively witnessed trace predicate contains a preprogrammed tower.
2. **(Clopen form.)** If \(P\) is clopen and nonempty, then \(P\cap\mathcal C\neq\varnothing\). Hence no nonempty two-sided finitely witnessed predicate can exclude all preprogrammed towers.
3. **(Index form.)** If \(P\) is index-decidable and \(P\cap\mathcal C=\varnothing\), then \(P\) has no finitely presentable instance; if "two-sided" means \(\exists\pi:P^\#(\pi)=1\) and \(\exists\pi':P^\#(\pi')=0\), no such \(P\) exists.
4. **(Dilemma.)** Let \(P\) be any total computable, trace-invariant predicate on codes of finite presentations. Then either (i) \(P\) accepts some finite presentation \(\pi\); but \(\pi\) is itself a preprogrammed tower, so \(P\) does not exclude preprogramming; or (ii) \(P\) rejects every finite presentation and is constant \(0\) on its entire domain, so it is not two-sided. There is no third case.

*Proof.* (1) If \(t\in P\) and \(P\) is open, some cylinder \([t\!\upharpoonright\!N]\subseteq P\). By Lemma 1 this cylinder contains \(c\in\mathcal C\), so \(c\in P\), contradiction. (2) A nonempty clopen set is open, apply (1). (3) Every finite presentation \(\pi\) has \(\mathrm{tr}(\pi)\in\mathcal C\); if \(P\cap\mathcal C=\varnothing\), \(P^\#(\pi)=0\) for all \(\pi\). (4) This is (3) in the index formulation: if some \(\pi\) has \(P^\#(\pi)=1\), then \(\mathrm{tr}(\pi)\in\mathcal C\) is realized by a preprogrammed tower; if none does, \(P\) is constant false on its domain. \(\square\)

**Remarks.**
- Theorem 1(4) is the sharpened Wave-3 Corollary 2.1: not merely "excludes all computable traces" but "any computable predicate either accepts a preprogrammed tower or is constant." This is the exact sense in which **no computable two-sided predicate survives the preprogrammed-tower counterexample**.
- The theorem is topological in the positive direction: it does not require the predicate be computable, only finitely positively witnessed. So no reformulation by an uncomputable open predicate can escape. The only escape from open predicates is to give up finite positive certificates (as \(\mathrm{NGA}\) does).
- The theorem does not say every *arbitrary* computable predicate fails under gadgets alone; gadget inflation is a separate boundary (Theorem 3) and a predicate that explicitly ignores sterile gadgets can be gadget-neutral. The joint obstruction is: open/clopen predicates die by density; encoding-relative predicates die by recoding (Theorem 2); monotone scalar predicates die by gadgets (Theorem 3).

### Theorem 2 (recoding boundary)

Assume (H3)–(H4).
1. **(Effective recoding.)** Every effective recoding \(\hat\rho\) is a homeomorphism of \(\mathcal T_{\mathrm{prog}}\) preserving \(\mathcal C\), open/closed/clopen sets, and index-decidability (up to computable translation of presentations). Hence Theorem 1 is independent of the choice of acceptable numbering and of the computable encoding of types. For any computable encoding \(e\) and trace \(t\), \(K(e(\hat\rho(t)\!\upharpoonright\!N))=K(e(t\!\upharpoonright\!N))+O(1)\); GA's rate positivity is recoding-invariant.
2. **(Hyper-invariance trivializes.)** If \(P\) is required to be invariant under *all* coordinatewise bijections \(\rho:\mathcal U_{\mathrm{eff}}\to\mathcal U_{\mathrm{eff}}\) (including noncomputable ones), then on the injective progressive traces all traces lie in a single orbit (for countably infinite \(\mathcal U_{\mathrm{eff}}\)), so \(P=\varnothing\) or \(P=\mathcal T_{\mathrm{prog}}\). Literal "encoding-free at any cost" is therefore vacuous; the strongest coherent reading is invariance under effective recodings (acceptable numberings).
3. **(No noncomputable encoding rescue.)** A noncomputable recoding \(\rho\) does not preserve \(\mathcal C\): it maps a computable trace to a noncomputable one. Thus a predicate defined by "the \(e\)-K-rate is positive" for a fixed noncomputable \(e\) is not invariant under changing \(e\) and is not a fabric-level encoding-free predicate. The only recoding-invariant content is intrinsic to the isomorphism types—computability/noncomputability of the type sequence and effective properties built from it.

*Proof.* (1) Coordinatewise computable bijection with computable inverse is a homeomorphism; both \(t\) and \(\rho(t)\) are computable from each other, so \(\mathcal C\) is preserved. Converting \(e(t\!\upharpoonright\!N)\) to \(e(\hat\rho(t)\!\upharpoonright\!N)\) is a fixed computable post-processing, giving \(K\)-bound \(O(1)\) both ways. (2) Any two injective sequences in \(\mathcal U_{\mathrm{eff}}\) are related by a bijection of the countable set \(\mathcal U_{\mathrm{eff}}\); choose the bijection coordinatewise on the two ranges and extend arbitrarily on the complements. (3) If \(t\in\mathcal C\) and \(\rho\circ t\notin\mathcal C\) for a noncomputable \(\rho\), then \(\rho\) does not induce a computable translation; conversely a predicate invariant under all such \(\rho\) is hyper-invariant and trivial by (2). \(\square\)

**Corollary 2.1 (encoding-relative status of GA).** GA is invariant under effective recodings but is *not* encoding-free: it needs a declared computable encoding \(e\) and universal machine \(U\); with a different noncomputable \(e\), the Kolmogorov rate can change. Thus GA is not a candidate answer to the Wave-4 encoding-free question, although it is a genuine encoding-relative generativity strengthening.

### Theorem 3 (gadget and finite-prefix no-go)

Assume (H1)–(H5).
1. **(Gadgets cannot rescue a finite positive witness.)** Let \(P\) be open, \(t\in P\) with witness prefix \(s=t\!\upharpoonright\!N\). Then every preprogrammed tower \(W7(f)\) extending \(s\) is in \(P\); and for any sterile gadget \(G\) with no construction edge to the chain (a disjoint union of W0/W2/W3/W6 banks), the fabric \(W7(f)\sqcup G\) has the same progressive trace prefix \(s\), so its designated-chain trace is also in \(P\) whenever \(P\) is evaluated on the designated chain or is gadget-neutral. Thus gadget inflation cannot convert an open positive witness into a W7-excluding predicate.
2. **(Gadget-inflation lemma, inherited.)** Let \(S\) be a statistic nondecreasing under disjoint union and unbounded on sterile fabrics. Then for every \(c\) there is a sterile fabric \(G_c\) with \(S(G_c)\ge c\); hence no threshold \(S\ge c\) and no claim "\(S\) is unbounded" is a one-sided certificate of CG, UA, GA, or NGA (Wave-2 T1 Prop. 2.1; Wave-3 T1 Prop. 2.1). This kills scalar/monotone proxies only; it is not a claim about arbitrary predicates.
3. **(Finite-horizon GA_N.)** For every \(N\) the predicate \(K(T_n)>2\log n+N\) on a finite prefix is open; by Theorem 1 it is satisfied by a preprogrammed tower. Hence no finite-horizon test certifies GA or NGA.

*Proof.* (1) By definition of the trace prefix and D3, \(W7(f)\) extends \(s\); openness gives \(W7(f)\in P\). Disjoint gadget events do not change the designated chain's trace or its finite prefix; if \(P\) is gadget-neutral or trace-based, the union remains in \(P\). (2) is the Wave-2 T1 disjoint-union lemma: sterile banks have no progressive chain, while \(S\) can be made arbitrarily large by \(n\) disjoint copies. (3) Direct from (1) and Lemma 1. \(\square\)

### Theorem 4 (maximality of \(\mathrm{NGA}\))

Assume (H3)–(H4). Among all trace predicates \(P\subseteq\mathcal T_{\mathrm{prog}}\) that exclude every preprogrammed tower (\(P\cap\mathcal C=\varnothing\)), \(\mathrm{NGA}=\mathcal T_{\mathrm{prog}}\setminus\mathcal C\) is the unique largest:
\[
P\cap\mathcal C=\varnothing\implies P\subseteq\mathrm{NGA}.
\]
Consequently every W7-excluding trace predicate has empty interior (no finite positive certificate) and is not clopen; if index-decidable, it is empty on finite presentations. \(\mathrm{NGA}\) itself is the maximal W7-excluding trace predicate, is comeager, but is neither open nor closed and not decidable.

*Proof.* \(P\cap\mathcal C=\varnothing\) means every \(t\in P\) is noncomputable, i.e. \(t\in\mathrm{NGA}\). Since \(\mathcal C\) is dense, \(\mathrm{NGA}\) has empty interior; any subset has empty interior. \(\mathrm{NGA}\) is not closed because \(\mathcal C\) is dense and not all of \(\mathcal T_{\mathrm{prog}}\) (by Proposition 2.5, every cylinder contains both computable and noncomputable traces, so neither set is open; \(\mathrm{NGA}\) is not open and its complement \(\mathcal C\) is not open, i.e. \(\mathrm{NGA}\) not closed). \(\mathrm{NGA}=\mathcal T\setminus\mathcal C\) and \(\mathcal C\) is countable, so \(\mathrm{NGA}\) is comeager. \(\square\)

**The trichotomy.** No trace predicate satisfies all three of:
\[
\text{(E) encoding-free (effective-recoding invariant)},\qquad
\text{(W) excludes all preprogrammed towers},\qquad
\text{(T) two-sided finitely witnessed (clopen) or index-decidable}.
\]
- `CG`/`UA`/`CBG`: (E) yes, (T) yes, (W) no (W5/W7 pass).
- `GA`: (W) yes, (T) no (asymptotic; finite horizons open), (E) no (needs \(e\)).
- \(\mathrm{NGA}\): (E) yes, (W) yes, (T) no (comeager non-open, non-closed, not decidable).
This is the precise replacement for the Wave-3 Corollary 2.1 dichotomy.

**General-fabric extension (open).** If a predicate on pointed fabrics is not trace-determined, Theorems 1(4) and 3(2) still apply when it is index-decidable on finite presentations or factors through a monotone gadget statistic. An open finite-diagram version requires a topology on finite partial presentations in which every finite valid partial diagram extends to a finitely presentable fabric; a finite diagram with conflicts/cycles may not extend to an infinite progressive chain, so the general statement is **[OPEN]** and would need a precise extension lemma plus a monotonicity/gadget-neutrality hypothesis. No unproven general version is claimed.

---

## 4. Exact quantifier forms and comparison table

| Predicate | Quantifier form | Encoding-free? | Excludes W7? | Two-sided finite test? | Verdict |
|---|---|---|---|---|---|
| `CG` (W2 T1) | \(\forall n\,\exists x_n\,\exists A_0\sqsubset\cdots\sqsubset A_n\) pairwise distinct types | yes | no | no (asymptotic; finite prefix open) | structural capacity only |
| `UA` (W2 T1) | \(\exists x\,\exists A_0\sqsubset A_1\sqsubset\cdots\) | yes | no | no | same |
| `CBG` (W3 T2) | \(\exists\) directed ideal \(I\,\forall n\,\exists x_n\in I\) coherent \(n\)-chain | yes (ideal-indexed) | no | no | branch-limit capacity |
| `GA` (W3 T1) | \(\exists x\,\exists\mathcal A\subseteq x:\liminf_n K_e(T_n)/n>0\) | no (needs computable \(e,U\)) | yes | no (asymptotic; finite `GA_N` open) | encoding-relative |
| `NGA` (this note) | \(\exists x\,\exists\mathcal A\subseteq x:\nexists\) total computable \(f\,\forall n\,\nu(f(n))=\tau(A_n)\) | yes (mod acceptable numbering) | yes | no (neither open nor closed) | maximal W7-excluding trace predicate |
| `OED^O` (W2 T1) | \(\exists\) observer \(O\): novelty + learnability along cofinal chain | no (observer-relative) | no (W7 passes for bounded predictor; fails for knowing observer) | depends on \(O\); architecture-relative | not fabric-level |
| literal encoding-free (hyper-invariant) | invariant under all bijections of \(\mathcal U\) | yes | only if empty | trivial | \(\varnothing\) or all traces |

**Quantifier notes.**
- The condition "\(\nexists\) total computable \(f\) enumerating the trace" is arithmetical relative to an effective indexing of partial computable functions; no exact arithmetical/projective level is needed for any theorem here—the load-bearing facts are the topological ones in Proposition 2.5 (empty interior, not open, not closed, comeager).
- If \(\mathcal U_{\mathrm{eff}}\) is finite, no infinite progressive trace exists (H3) and `CG` already fails by Wave-2 T1 Theorem 1; hence all density/comeager statements implicitly use \(\mathcal U_{\mathrm{eff}}\) countably infinite, which is forced by the existence of arbitrarily long progressive chains.
- The Wave-3 conflict/local-section quantifiers (D8/D9, `CBG`, `CG_Γ`) carry over by replacing the type trace with the branch/section trace. The density no-go applies to any **single** trace: a branch-local open predicate is satisfied by a preprogrammed branch. A *conflict-robust* predicate requiring every maximal branch to be noncomputable can exclude one-branch preprogramming? No: a preprogrammed tower fabric with only one branch is a counterexample to "every maximal branch noncomputable"; to satisfy conflict-robust \(\mathrm{NGA}\), every cofinal/maximal branch must be noncomputable, giving a stronger (and harder) condition not studied here. State as **[OPEN]**.

**Relation to `OED^O` in detail.** `OED^O` is a two-place predicate \(\mathrm{OED}^O(\mathcal F,O)\) with \(O\)'s model class, access, and loss \(l_O\) supplied. Fixing \(O\), it can be two-sided and effectively testable in finite windows, but it is not fabric-level. The two directions of independence from Wave-3 Prop. 2.2 transfer verbatim to \(\mathrm{NGA}\): \(\mathrm{NGA}\) does not imply \(\mathrm{OED}^O\) (W8 with an observer who knows the oracle has zero novelty while \(\mathrm{NGA}\) holds), and \(\mathrm{OED}^O\) does not imply \(\mathrm{NGA}\) (a computable W7/W5 tower can produce novelty/learnability for a bounded predictor while \(\mathrm{NGA}\) fails). What is new here is that no choice of \(O\) can make an observer-relative predicate **encoding-free fabric-level**: \(O\)'s architecture is itself a supplied presentation, and if the architecture is computable, the preprogrammed-tower density argument applies to the pair (fabric, architecture) as a finite presentation.

---

## 5. Literature and prior-art ledger (targeted, not a long loop)

*All external items below are recorded at the level stated; inherited items are not re-fetched. No novelty is claimed for the ingredients; the intended contributions are the density no-go (Theorem 1), recoding boundary (Theorem 2), maximality of \(\mathrm{NGA}\) (Theorem 4), and the exact trichotomy.*

- **[P] E. Holloway and R. J. Marks (2018), "Observation of Unbounded Novelty in Evolutionary Algorithms is Unknowable," in *Artificial Intelligence and Soft Computing* (ICAISC 2018), LNAI 10841, Springer, pp. 395–404, DOI 10.1007/978-3-319-91253-0_37.** URL `https://robertmarks.org/REPRINTS/2018_Observation-of-Unbounded-Novelty.pdf`. Primary PDF fetched and read this pass. Verified: abstract p. 395 ("we prove no algorithm can detect unlimited novelty"); §3.4 pp. 401–402: any axiom system that identifies novelty when added yields a proof of conditional complexity positive at arbitrarily large \(M\), contradicting Chaitin's incompleteness theorem applied with bound \(L\) depending on the axioms; conclusion p. 402: "there is no reliable method of identifying an endless degree of novelty, nor of producing only novel bitstrings"; bound depends on the Kolmogorov complexity of the axioms. Relevance: independent prior argument that unbounded novelty detection is non-algorithmic. **Difference from this note:** their result is proof-theoretic (Chaitin incompleteness, consistent axiom system), ours is topological/recoding (density of computable traces in the prefix topology) and yields the stronger clopen/index-decidable no-go plus the maximality of \(\mathrm{NGA}\). No priority claim is made for the general theme.
- **[P-abs] S. Hernández-Orozco, F. Hernández-Quiroz, H. Zenil (2018), "Undecidability and Irreducibility Conditions for Open-Ended Evolution and Emergence," *Artificial Life* 24(1):56–70; arXiv:1606.01810v4 HTML fetched this pass.** Verified from fetched HTML: abstract ("decidability imposes absolute limits to the stable growth of complexity in computable dynamical systems. Conversely, systems that exhibit (strong) open-ended evolution must be undecidable"); §1.4 Definition 2 (strong OEE: complexity strictly increases along a subsequence and does not drop significantly, with \(\gamma(j)\)); §2.1 Theorem 5 (Time Complexity Stability): for computable systems \(S,S'\), \(|K(M_t)-K(t)|\le c\) etc.; §1.3 complete-description bound \(K(\langle(S,\langle M_t\rangle)\rangle)\le K(S)+K(M_0)+K(t)+O(1)\). Relevance: independent prior result that computable dynamics cannot sustain unbounded reliable complexity growth and that strong OEE requires undecidability. **Difference:** their complexity measures are sophistication/logical depth/coarse sophistication and their dynamics are a supplied time-indexed rule \(S(M_0,t)\); the present note works on the abstract trace of operational types with no supplied time, and proves a finite-witness density obstruction rather than an incompleteness theorem.
- **[W3, inherited primary reads]** Banzhaf et al. (2016), *Theory in Biosciences* 135:131–161, DOI 10.1007/s12064-016-0229-7 (open-endedness relative to model/meta-model; finite discrete conjecture); Corominas-Murtra, Seoane, Solé (2018), *J. R. Soc. Interface* 15:20180395 (Axioms 3.1–3.3; asymptotic uncomputability consequence); Hughes et al. (2024), ICML/PMLR 235 §2.1 pp. 2–3 (`OED^O` observer-relative novelty/learnability); Bennett (1988), logical depth, Def. 1, Thm 1, §5; Winskel (1987), event structures, Defs. 1.1.1–1.1.2. As recorded in Wave-3 T1 §8 and Wave-2 T1; not re-fetched this pass.
- **[S] A. Nies (2004), "Lowness properties and randomness," *Advances in Mathematics* (search result DOI 10.1016/j.aim.2004.10.006), and Downey–Hirschfeldt search snippets on K-triviality.** Snippet states \(K(X\!\upharpoonright\!n)\le K(n)+O(1)\) for K-trivial sets, every computable set is K-trivial, and Solovay gave a noncomputable K-trivial set. Used only for the qualified strictness Proposition 2.4; not re-read in full; not load-bearing.
- **[Internal]** Wave-2 T1 (Defs. 1–4, six predicates, Prop. 2.1 gadget inflation, Theorems 1–3); Wave-3 T1 (GA, Theorems 2–4, Cor. 2.1, W8); Wave-3 T2 (CBG, parity/process quantifiers); `SYNTHESIS_WAVE3.md` §2–§5. Internal reports, not external primary evidence.
- **Search queries this pass:** "open-ended evolution undecidability Kolmogorov complexity computable systems Hernández-Orozco Zenil"; "algorithmic complexity open-endedness uncomputable open-ended evolution novelty definition"; "K-trivial sequences noncomputable K(prefix) K(n) O(1)". Results: Holloway–Marks PDF (primary fetched), Hernández-Orozco arXiv HTML (primary fetched), Nies/Downey snippets (search-level), plus secondary OEE overview pages (not relied on). No exact prior statement of the density/maximality no-go was found; no novelty claim beyond this lane's formulation is made.

---

## 6. Residual risks, open problems, validation, manifest

**Residual risks.**
1. \(\mathrm{NGA}\) is defined only relative to an effective interface syntax (H3); if operational types are semantic classes without effective presentation, the predicate is undefined. This is not an encoding choice but a real domain restriction.
2. The density theorem is exact for **trace predicates** (and index-decidable finite-presentation predicates); a general fabric predicate that depends on unbounded causal structure and is not trace-determined is covered only by Theorem 1(4) (index form) and Theorem 3(1) (open finite-witness + gadget-neutral form). The fully general finite-diagram topology is **[OPEN]**.
3. \(\mathrm{NGA}\) is maximally non-effective: it has no finite positive or negative certificate, is not decidable, and is comeager in the trace space. This is a genuine no-go boundary, not a defect that can be repaired by a cleverer encoding.
4. The strictness \(\mathrm{NGA}\not\Rightarrow\mathrm{GA}\) uses noncomputable \(K\)-trivial sets at search-snippet level; if a reviewer requires a primary proof, that proposition can be downgraded or re-verified without affecting Theorems 1–4.
5. Conflict-robust/indefinite-order \(\mathrm{NGA}\) is only sketched (`NGA_B`, conditional `NGA_Γ`); no process-matrix theorem is claimed. Architecture-relative two-place predicates are not classified beyond the observation that they are not fabric-level.
6. No geometry, dimension, curvature, quantum, or physical lift is claimed. No claim is made that \(\mathrm{NGA}\) is the "right" biological notion of generativity; it is the maximal encoding-free trace predicate excluding preprogramming under the stated hypotheses.
7. Literature verification: Holloway–Marks and Hernández-Orozco primary texts were fetched and read this pass; Nies/K-triviality is search-snippet only; Wave-2/3 inherited sources are as recorded in the prior notes.

**Open problems.**
- (O1) General finite-diagram topology and a fabric-level (non-trace) density no-go, or a counterexample predicate that separates there.
- (O2) Conflict-robust \(\mathrm{NGA}\): every cofinal/maximal branch noncomputable, with a compactness/cofinality criterion (combine Wave-3 T1 D8, T2 Theorem 1).
- (O3) Effective presentability of semantic operational equivalence; can \(\tau\equiv\) be decidable on a useful class of finite fabrics so that \(\mathrm{NGA}\) is arithmetical rather than undefined?
- (O4) Homogeneous finite-rule realization of W8 or of a noncomputable trace without oracle labels (Wave-3 T1 O2), and whether a bounded local rule plus oracle boundary can realize \(\mathrm{NGA}\).
- (O5) Architecture-relative generativity \(\mathrm{ARG}(\mathcal F,O)\) as a two-place predicate with a provable independence from \(\mathrm{NGA}\) and `GA`, and whether any canonical choice of \(O\) exists.

**Validation.** No code, process, or Lean was run for this note; it is a hand-proof note. The only arithmetic/combinatorial content beyond the cited definitions is the cylinder-extension argument in Proposition 2.5 (explicitly constructive: enumerate fresh types and append; diagonalize a noncomputable binary sequence into fresh codes). The density and maximality claims are elementary set/topology consequences of that argument. No finite computation is needed or claimed. If a reviewer wants a machine check, Proposition 2.5's finite-prefix extension can be exhaustively checked on a toy finite alphabet, but that would illustrate only syntax, not the computability claim.

**Changed files.** Created `notes/computation_as_spacetime/wave4/T1_encoding_free_generativity.md`; no other file modified; no commit; no staged files.

**Word-count / structure check.** The note is self-contained: definitions (§1), positive candidate (§2), no-go theorems (§3), quantifier/comparison table and `OED^O`/conflict relations (§4), literature (§5), risks/open/validation (§6).
