# 01 — Artificial Life, Autopoiesis, Organizational Closure, Self-Reproducing Automata, Autocatalytic Sets, Algorithmic Information and Individuality

**Program:** Spontaneous, Self-Maintaining Organization
**Lane:** literature source review (artificial life / autopoiesis axis)
**Date:** 2026-12-31
**Prepared by:** research-worker
**Status:** source-review note. No empirical claims are made here; all claims below are attributed to a source or explicitly labelled as assessment. Novelty statements are relative to the sources read for this note and are not global novelty claims.

---

## 0. Bottom line (for synthesis)

- **Established core.** The 1960s–1980s literature contains several rigorous *definitional and existence* results: autopoiesis as a network of component production that regenerates itself and its boundary (Varela, Maturana & Uribe 1974; Maturana 1975); von Neumann's construction-universal, computation-universal self-reproducing automaton (von Neumann 1966, via Burks 1969); Langton's non-universal self-reproducing loop (1984); RAF (reflexively autocatalytic, food-generated) set theory with a polynomial-time maxRAF algorithm (Hordijk & Steel 2004); and the Eigen–Schuster quasi-species/error-threshold analysis (1977). These establish *logical/structural possibility*, not spontaneous typicality.
- **The literature repeatedly separates self-maintenance, reproduction, and generativity.** Autopoiesis was explicitly defined *without* making reproduction constitutive (Varela et al. 1974). Conversely, self-reproducing automata are fragile and require an empty, disturbance-free environment (McMullin 2004). RAFs are "necessary (although not sufficient) for life-like behavior" (Hordijk & Steel 2018). The program's seven levels therefore cut across distinctions that the literature already recognises but does not organise as a hierarchy.
- **The "trivial copying / encoded shape" problem is old and recurrent.** Burks (1969) required a self-reproducer to also be a Turing machine to exclude a single cell "reproducing" by infection; Langton (1984) rejected modulo-2 "passive reproduction" where the transition rule does the copying; Doubrovinski (2026, preprint) proves that a rule that copies every pattern (parity rule) defeats count-based definitions and that observation of a run alone cannot distinguish construction from copying. Hand-designed initial loops, hand-tuned transition rules, and supplied catalysts/grids are pervasive in the constructive models.
- **Boundary/individuation is a load-bearing condition, not a detail.** Autopoiesis requires a self-produced boundary that creates the conditions for its own production; RAF theory has no explicit boundary and must add one by treating a boundary as an extra catalyst (Hordijk & Steel 2015); McMullin (2004) proposes a "two cells in contact must not merge" individuation test; Krakauer et al.'s informational individuality depends on the chosen partition and time scale; Banzhaf et al. (2016) call individuality the "mother of all shortcuts".
- **Limits to generativity are established as clearly as possibilities.** Vasas, Szathmáry & Santos (2010) show that compositional inheritance in the GARD model is too inaccurate for selection to maintain fitter compositional genomes; Bedau (1998) reports that no artificial evolutionary model had shown continually growing supple adaptation; Banzhaf et al. (2016) argue finite systems cannot be theoretically open-ended; Holloway & Marks (2018) prove that no algorithmic detector or consistent axiomatic system can certify unbounded novelty. These are direct boundary conditions for the program's Level 7.
- **Schedules and clocks are mostly assumed away.** Almost all constructive models use synchronous global cellular-automaton update or well-mixed ODE/Gillespie kinetics with a global time parameter. I found no treatment of the program's central schedule phenomenon (existential reachability vs typical schedule vs fair-schedule robustness), nor of scheduler information as a quantity. This is the clearest gap and potential new contribution of the program relative to this literature.
- **What would be new relative to this literature (if established):** an explicit seven-level implication/counterexample map; a schedule/causal-equivalence-sensitive theory of organization; rootless homogeneous spontaneous organization with decay and repair closure and no supplied potential connectivity; endogenous-time emergent geometry; and unbounded cumulative-capacity measures not reducible to site/event counts. The literature supplies substantial predecessors and counterexamples for each, but does not formulate these as a single programme.

---

## 1. Scope, orientation, and evidence labels

This review was carried out under the governing question of `DIRECTION.md` — what sustained, generative organization requires of a computational/causal fabric — and under the Spontaneous Organization program brief's instruction to separate established results, rediscovery, and genuine new contributions. It covers the requested axes: artificial life, autopoiesis, organizational closure, self-reproducing automata, origin-of-life autocatalytic sets, and algorithmic information/individuality.

**Orientation record (required by AGENTS.md).**

1. **Conceptual question addressed.** Under what conditions can locally interacting, initially interchangeable components develop persistent, differentiated organization that maintains and enables itself, and what does this require of causal order and scheduling? This note asks what the artificial-life/autopoiesis/origin-of-life literature already establishes about that question.
2. **Alternatives and assumptions.** The literature offers at least six competing formalisms for "self-maintaining organization": autopoiesis (production closure + self-produced boundary), (M,R) closure to efficient causation, the chemoton (stoichiometrically coupled metabolism/genetic cycle/membrane), RAF/autocatalytic sets (catalytic closure + food generation), self-reproducing automata (description + universal constructor + copier), and informational individuality (past–future predictive information). Each supplies a space/lattice, a reaction or catalysis relation, a food set, and/or a global update schedule; each therefore embeds assumptions that the program is trying to make explicit.
3. **What counts as advance, boundary, or failure.** Advance: a formal implication/counterexample map between levels of organization, with weakest extra conditions; boundary: sharp negative results, impossibility/triviality theorems, and counterexamples; failure: mistaking a supplied design or definitional closure for spontaneous organization, or replacing organization by a count.
4. **Avoiding count/checklist progress.** The review does not treat "number of definitions" or "number of models" as progress; it records which claims are theorems, which are simulation reports, which are definitions, which are programmatic proposals, and which are contested.
5. **Unresolved.** Schedule dependence, rootless homogeneous generation, repair closure, endogenous geometry, unbounded cumulative development, and physicality/implementation status remain open in the reviewed literature; findings below should redirect the program away from importing synchronous-lattice assumptions.

**Evidence labels used throughout.**

- `[P]` — primary source read directly (full text, or the indicated sections/pages).
- `[P-abs]` — primary abstract/metadata only, or primary text known only through a verbatim quotation in another source; not full-text verified.
- `[R]` — review or secondary summary; used for context and cross-checking only.
- `[PRE]` — preprint; not peer reviewed.
- `[PROG]` — programmatic, conjectural, or interpretive proposal rather than an established formal result.
- `[CONTESTED]` — active scientific/philosophical dispute.

Quotations follow the extracted text; obvious OCR artefacts are corrected silently. Where page numbers were available from the fetched primary text they are given; section numbers are given where pagination was unreliable. Where a claim is my assessment rather than the source's, it is marked **Assessment**.

---

## 2. Artificial life as a research programme: definitions, method, and limits

### 2.1 Langton's definition and the "life-as-it-could-be" programme

Langton's 1989 introduction defines the field as follows (quoted verbatim in Langton's later retrospective, which identifies it as taken from the 1987 Los Alamos proceedings introduction) `[P-partial via Langton, "A New Definition of Artificial Life"]`:

> "Artificial Life is the study of man-made systems that exhibit behaviors characteristic of natural living systems. It complements the traditional biological sciences concerned with the analysis of living organisms by attempting to synthesize life-like behaviors within computers and other artificial media. By extending the empirical foundation upon which biology is based beyond the carbon-chain life that has evolved on Earth, Artificial Life can contribute to theoretical biology by locating life-as-we-know-it within the larger picture of life-as-it-could-be."

The same retrospective states the programme's methodological commitments: biology works analytically downward from the organism; Artificial Life "starts at the bottom, viewing an organism as a large population of simple machines, and works upwards synthetically"; the "key concept in AL is emergent behavior"; natural life "emerges from out of the organized interactions of a great number of non-living molecules, with no global controller"; the method is "bottom-up, distributed, local-determination of behavior" `[P-partial]`.

**Status.** Established as the field's founding self-definition and methodology `[P]`; the substantive claim that life is a substrate-independent formal phenomenon is a programme postulate, not a theorem `[PROG]`.

**Critical qualification from inside the field.** Bedau (1998) distinguishes *functionalism* from *computationalism*: supple adaptation can be multiply realised and could in principle be realised in a computational medium, but "the suppleness of that form makes the process noncomputational" — it cannot be captured by a fixed algorithm `[P]`. McMullin (2004) reviews the Fleischaker debate over whether computational models are "simulations" or "realisations" of life, and Di Paolo (2005, n.3) presses the worry that removing physicality from autopoiesis would elevate "trivial examples such as attractor states in cellular automata to the category of the living" `[R/P]`. This is directly relevant to the program's ban on mistaking artefacts of the representation for organization.

### 2.2 Open-endedness, novelty, and the limits of finite simulations

**Bedau (1998)** `[P]` proposes life as *supple adaptation*: the ongoing production of significantly new adaptive responses to new challenges, not merely the capacity to adapt. His definition: "X is living iff (1) X is a supplely adapting system, or (2) X is explained in the right way by a supplely adapting system." He stresses the difference between a *capacity* and its exercise: a system that could undergo supple adaptation but never does "could be alive but never is." Crucially for the program, he reports the negative state of the art: "not a single artificial evolutionary model has unambiguously shown the sort of continually growing supple adaptation evident in the biosphere," and "the problem seems to be that no existing model creates a continually unfolding accessible space of new adaptive innovations" (§4). He also notes (§3.1) that the simplest plausible supplely adapting systems are autocatalytic chemical networks, and that this would classify some non-living chemical/crystal/economic systems as "living" if they exhibit supple adaptation — he accepts the counterintuitive consequence rather than treating it as a refutation. `[P; interpretation PROG]`

**Banzhaf et al. (2016)** `[P]` provide the most explicit formal vocabulary for open-endedness in ALife:

- **Type-0 novelty (variation):** change within a fixed model/state space (allele change, bit flip).
- **Type-1 novelty (innovation):** change that alters the model, adding/removing a type or relation but conforming to the meta-model (new species, new production technology).
- **Type-2 novelty (emergence):** change that alters the meta-model, e.g. a new level of organization; a major evolutionary transition is type-2.
- **Open-ended system:** a system with the ability to continually produce open-ended events (innovation or emergence).
- **Theoretically open-ended vs effectively open-ended:** the former may be demonstrable mathematically but is questionable in a finite universe; the latter is plausible in finite physical systems (open-ended "so far") but questionable in a mathematical universe.
- **Hard limits:** they argue finite discrete systems cannot be theoretically open-ended (exponential exhaustion of level-0 entities as levels grow; reduced selection efficiency at higher levels), and physical systems face downward limits (innovation requires sufficiently large size; quantum effects constrain small scales). Simulations face exponential resource costs and slower higher-level timescales.
- **Shortcuts:** they define a shortcut as a hard-coded design optimisation that implements higher-level properties directly rather than letting them emerge. Individuality is "the mother of all shortcuts"; replication and fitness are further common shortcuts. They claim "all ALife simulators designed and implemented so far have used some kind of shortcuts," and recommend declaring them rather than smuggling them in.

**Holloway & Marks (2018)** `[P]` prove a complementary negative result from algorithmic information theory. A necessary condition for a bitstring $b_N$ to be novel relative to a population $\{b_1,\dots,b_{N-1}\}$ is positive conditional Kolmogorov complexity, $K_c(b_N \mid b_1,\dots,b_{N-1}) \ge 1$. If an axiomatic system or algorithm could reliably detect such novelty for unboundedly many $N$, then it could prove arbitrarily large lower bounds on the joint Kolmogorov complexity of the population, contradicting Chaitin's incompleteness theorem. Hence: "there is no reliable method of identifying an endless degree of novelty, nor of producing only novel bitstrings." Their proof assumes consistency (no false positives/negatives); the bound depends on the axioms; and they explicitly do not rule out novelty occurrence — only its unbounded algorithmic certification. `[P; caveat: the "or producing" half needs care and is their claim; the detection impossibility is the load-bearing theorem]`

**Program implication.** Level 7 ("sustained unbounded cumulative development") cannot be established by a long finite run, and cannot be "observed" by any finite algorithmic detector as truly unbounded. It must be formulated as an unbounded family/capacity with explicit resource scaling, exactly as Banzhaf et al.'s distinction between theoretical and effective open-endedness suggests. Any finite-world experiment claiming Level 7 is using a shortcut or an asymptotic promise. This is a boundary result, not a refutation of the programme.

---

## 3. Autopoiesis and organizational closure

### 3.1 Varela, Maturana & Uribe (1974): autopoiesis, the six-point key, and the minimal model

**Primary definition** `[P, §3]`:

> "The autopoietic organization is defined as a unity by a network of productions of components which (i) participate recursively in the same network of productions of components which produced these components, and (ii) realize the network of productions as a unity in the space in which the components exist."

They immediately contrast *organization* with *structure*: "the same organization may be realized in different systems with different kinds of components as long as these components have the properties which realize the required relations" `[P, §2]`. This is the same distinction the program draws between organization and implementation/representation.

**Reproduction is explicitly not constitutive** `[P, §1, §5]`: "reproduction and evolution are not constitutive features of the living organization"; "for reproduction to take place there must be a unity to be reproduced: the establishment of the unity is logically and operationally antecedent to its reproduction"; the organization reproduced is the autopoietic organization, and reproduction is a fragmentation of a distributed autopoiesis. Evolution, in turn, requires a historical network of successively generated autopoietic unities.

**The six-point key for deciding whether a unity is autopoietic** `[P, §9]`:

1. Determine, through interactions, whether the unity has identifiable boundaries.
2. Determine whether there are constitutive elements/components of the unity.
3. Determine whether the unity is a mechanistic system whose component properties satisfy relations determining interactions/transformations.
4. Determine whether the boundary components constitute the boundary through preferential neighbourhood relations/interactions between themselves, as determined by their properties.
5. Determine whether the boundary components are produced by interactions of the components of the unity (by transformation of previously produced components, or transformations/couplings of non-component elements entering through the boundary).
6. Determine whether all other components are also produced by interactions of components, and whether components not produced by other components participate as necessary permanent constitutive components in the production of other components.

**The minimal model** `[P, §6, §7, Appendix]`:

- Two-dimensional grid; particles: substrate $S$ (denoted 0), catalyst $K$, link $L$, bonded link $BL$; movement by random walks; holes can exist.
- Reactions: production $K + 2S \to K + L$ (catalysed); disintegration $L \to 2S$ (uniform probability $P_d$ per link per time step, independent of bonded/free); bonding (concatenation) of $L$ particles into chains, each $L$ at most two bonds; no unbonding.
- Chains of bonded $L$ are permeable to $S$ but impermeable to $K$ and $L$; a closed chain encloses catalysts and links. Production inside the closure builds up $L$ concentration; disintegration creates ruptures; a mobile internal $L$ can repair the rupture before $K$ escapes.
- Reported results: ongoing self-maintenance under component turnover, and spontaneous generation of an autopoietic unity from components (reported and illustrated in the original paper; McMullin 2004 describes the latter as spontaneous establishment from a randomised initial arrangement of particles).
- The paper's own necessary-conditions summary `[§7]`: components need "specificity of interactions, forms of linkage, mobility and decay"; none are dispensable; "the necessary feature is the presence of a boundary which is produced by a dynamics such that the boundary creates the conditions required for this dynamics."
- Quantitative condition from the appendix `[P]`: "A disintegration probability of less than about .01 per time step is required in order to achieve any viable structure at all (these must contain roughly ten L units at least to form a closed structure with any space inside)."

**Qualifications and counterexamples (primary and reimplementation).**

- **The catalyst $K$ is not produced by the network.** McMullin (2004, §3) notes this is *prima facie* a violation of production closure; the six-point key's point 6 equivocates by allowing "necessary permanent constitutive components." In the 1974 model, $S$ enters from the environment and $K$ is a permanent seed. Later elaborations (Breyer et al., cited by McMullin) allowed $K$ production `[R]`. For the program, this is a supplied asymmetry/catalyst, not spontaneous closure. `[P/R]`
- **The published algorithm under-determines the reported phenomenon.** McMullin & Varela (1997) and McMullin (2004) report that re-implementing the 1974 algorithm fails: free $L$ particles bond prematurely, become immobile, clog the interior, and remove the mobile repair supply. Examination of recovered FORTRAN IV source revealed an undocumented interaction — **chain-based bond inhibition** — that suppresses bonding of free $L$ near any chain. Once restored, the reported ongoing self-repair is reproduced. McMullin argues (a) this is an ad hoc but still local and time-independent interaction, so it does not undermine the interest of the phenomenon; (b) it restricts the mechanism to comparatively small cells and "will not easily support growth, or, more particularly, cell reproduction by fission"; (c) it refutes the later suggestion (Letelier et al.) that the result shows autopoiesis is non-computable or merely a coding artefact. `[P/R]`
- **Spontaneous generation is a simulation report, not a theorem.** It depends on the stochastic particle model, initial density, grid size, and the restored inhibition interaction. `[P]`

### 3.2 Maturana (1975), Maturana & Varela (1980), Varela (1979): organization, autonomy, and generalized closure

**Maturana (1975)** `[P]` restates the definition:

> "[A] dynamic system defined as a unity by relations that constitute it as a network of processes of production of components which: (a) recursively participate through their interactions in the generation and realization of the network of processes of production of components which produced them; and (b) constitute this network of processes of production of components as a unity in the space in which they (the components) exist by realizing its boundaries."

He adds the homeostatic formulation: autopoietic systems "operate as homeostatic systems that have their own organization as the critical fundamental variable that they actively maintain constant"; "all their (dynamic) states are states in autopoiesis and lead to autopoiesis"; in this sense they are "closed systems." Organization and structure are distinguished: a system remains the same unity only while its organization remains invariant; structural change without organizational change preserves identity `[P]` (Maturana's "Preliminary concepts").

**Self-reproduction and heredity without coding** `[P]`: under a uniform distribution of components across the unity, "self-reproduction is a trivial consequence of a simple mechanical fragmentation of the autopoietic unity, and heredity a necessary consequence of the uniform distribution of the components. ... No copying takes place, and no notion of program, of coding or of transmission of information is necessary." He adds that "notions such as program, coding or transmission of information do not apply to the operation of state-determined systems." He also claims that "the theory reveals living systems as having a fundamentally simple organization which can arise spontaneously, and inevitably, in any part of the universe when certain conditions are given."

**Assessment.** The last claim is a strong theoretical/conceptual assertion, not a demonstrated dynamical inevitability. The "trivial consequence" of reproduction depends on the strong uniformity assumption; the program should not inherit it as a theorem. The distinction between organization and structure, and the claim that information-talk is observer-relative in Maturana's sense, are important conceptual predecessors to the program's separation of observable/interventional and causal/representational levels. `[P; interpretation PROG]`

**Maturana & Varela (1980)** is the canonical book statement of autopoiesis; the definition is substantially the same as the 1975/1974 formulations `[P-abs/R]`. **Varela (1979)** generalises: "autonomy or generalized operational closure" is the class of self-producing processes occurring in arbitrary domains; autopoiesis is the restriction of this class to the physical, molecular domain (as characterised by Di Paolo 2005, n.3) `[R]`. Di Paolo notes the unresolved worry that this generalisation may admit "trivial cases of autonomy" and that "physicality brings more to the interpretation of autopoiesis than initially anticipated." `[R]`

### 3.3 Adaptivity, agency, functions, and closure of constraints

**Di Paolo (2005)** `[P]` argues autopoiesis alone does not yield sense-making or agency, and introduces **adaptivity** as an additional property:

> "A system's capacity, in some circumstances, to regulate its states and its relation to the environment with the result that, if the states are sufficiently close to the boundary of viability, (1) tendencies are distinguished and acted upon depending on whether the states will approach or recede from the boundary and, as a consequence, (2) tendencies of the first kind are moved closer to or transformed into tendencies of the second and so future states are prevented from reaching the boundary with an outward velocity."

Key qualifications `[P]`: the viability set is assumed finite, bounded, possibly time-varying; robustness (endurance in a range of perturbations) does not imply adaptivity; adaptivity is "not a direct consequence of the definition of autopoiesis but an elaboration of it"; "robustness without adaptivity is far from being an exotic or empirically empty possibility"; "agency is not implied by autopoiesis and adaptivity combined"; the chemoton is given as an example of an adaptive autopoietic system with internal regulation but without active regulation of external conditions. This directly supports the program's refusal to assume a total hierarchy: Level 5 does not imply Level 6, and self-maintenance does not imply adaptivity/agency.

**Mossio, Saborido & Moreno (2009)** `[P]` formalise an organisational account of biological functions. Their key moves:

- **Organizational closure** is "a circular causal relation between some macroscopic (or higher-level) pattern or structure and the microscopic (or lower-level) dynamics and reactions"; it grounds teleology/normativity but is **not sufficient** for functional attribution.
- **Counterexample:** flames, hurricanes, dissipative structures have closure but their components have no functions; "minimal self-maintaining systems, such as flames or hurricanes, do instantiate closure, but their components do not have functions" (p. 825).
- **Organizational differentiation** is the second requirement: the system must generate distinct, localisable structures making different contributions to its self-maintenance. "Even high material complexity, however, does not imply organizational differentiation, and thus does not imply functions" (p. 826). A one-catalyst autocatalytic set is their example of a closed self-maintaining system with no functional differentiation.
- **Definition** (p. 828): trait $T$ has a function iff it is subject to organizational closure $C$ in a differentiated self-maintaining system $S$; conditions: $C_1$: $T$ contributes to maintenance of organization $O$ of $S$; $C_2$: $T$ is produced and maintained under constraints exerted by $O$; $C_3$: $S$ is organizationally differentiated. Self-maintenance is explicitly context-dependent, not independence from the environment (n.5).

**Assessment.** This is a substantive counterexample to any inference "closure/self-maintenance ⇒ function/differentiation," and it anticipates the program's distinction between maintenance and generative differentiation. It is a framework/definitional proposal with illustrative counterexamples, not a dynamical theorem. `[P; status: conceptual/definitional]`

**Montévil & Mossio (2015)** `[P]` give a formal characterisation of biological organisation as **closure of constraints**. They distinguish *processes* (all thermodynamic changes under nonequilibrium open conditions) from *constraints* (entities conserved/symmetric at a relevant time scale that act on processes). Definitions (Definitions 2–4):

- **Dependence between constraints:** $C_1$ is a constraint at scale $\tau_1$, and there is an object $C_2$ that at scale $\tau_2$ is a constraint on a process producing relevant aspects of $C_1$; then $C_1$ depends on $C_2$, and $C_2$ is generative for $C_1$.
- **Direct dependence:** $C_1$ depends on $C_2$ and at least one relevant aspect is maintained by a process directly constrained by $C_2$ (not merely via a chain).
- **Closure (Definition 4):** a set $\mathcal C$ of constraints realises *overall closure* if (1) each $C_i$ depends directly on at least one other $C_j\in\mathcal C$ (dependent); (2) at least one other $C_j\in\mathcal C$ depends on $C_i$ (generative). *Strict closure* adds (3) $\mathcal C$ cannot be split into two closed sets.
- **Multiscale requirement:** every constraint has a scale at which it is a constraint and a scale at which it is produced/maintained; closure requires at least one constraint with $\tau_s-\tau_d>0$ and another with $\tau_s-\tau_d<0$ (both slow and fast dependence).
- **Context and boundary:** closure is context-dependent, not thermodynamic isolation; it is not the same as a cycle of processes (the hydrologic cycle is their counterexample); the set of constraints subject to closure defines the system, while other constraints belong to the environment; "maximally closed systems" are the proposed lower boundary of ascription.
- **Tentativeness:** their proposal to measure a "tendency to closure" via $\delta K(\mathcal V,l)$ (spatial packing of closure dependencies) is explicitly preliminary and hypothetical; "we conjecture" and "this still preliminary" are their words.

**Assessment.** The definitions are precise and more general than autopoiesis (they do not require a spatial boundary or physical chemistry). They do not derive closure from homogeneous local dynamics; they are a classification of an already-given closed organisation. The "tendency to closure" measure is a proposal, not an established result, and would need independent validation and controls (e.g. against non-closed structures of comparable size). `[P]`

**Rosen's (M,R) systems and closure to efficient causation.** Rosen (1958, 1991) proposed metabolism–repair systems with *closure to efficient causation*: metabolism transforms substrates into products; repair/replacement regenerates catalysts from products; the repairers are themselves regenerated by the system so that no external agency supplies the causes. **Letelier, Soto-Andrade, Guíñez Abarzúa, Cornish-Bowden & Cárdenas (2006)** `[P]` reconstruct the algebra: metabolism is a map $f:A\to B$; replacement is a selector $F:B\to \mathrm{Map}(A,B)$; organizational invariance is an operator $b:\mathrm{Map}(A,B)\to \mathrm{Map}(B,\mathrm{Map}(A,B))$ satisfying $F(b)=f$ with a unique solution $F$ for each $f$. They clarify that the central result requires the invertibility of an evaluation map $\mathrm{Ev}_b$; if the function sets are unrestricted ($\mathrm{Map}(A,B)$), "Rosen's conjecture is definitely false; it only holds under the very restricted condition $|H(X,Y)|\le |Y|$." They find $|B|\approx|M|\approx|S|$ is required, show an arithmetic model (mod 12) satisfying it, and show a simple three-reaction metabolic model that is an $(M,R)$ system *and* autocatalytic network but fails organizational invariance because the selector is multivalued. They state: "an autocatalytic set ... is not necessarily an $(M,R)$ system with organizational invariance. The two ideas, although related, are different in a fundamental way" (p. 958). They also note Rosen never specified the conditions or gave a biological example, and that constructing $b$ is a difficult "realization problem." `[P]`

**Assessment.** This is an important boundary result: *formal closure to efficient causation is not automatic* and requires substantive restrictions; moreover an autocatalytic network can fail the $(M,R)$ closure condition. Letelier, Marín & Mpodozis (2003) (as quoted by McMullin 2004) and later work by Cárdenas et al. (2010) advance non-computability claims about autopoiesis/closure; McMullin (2004) argues the 1997 reimplementation refutes the inference used to support them (the proposal/claim should be treated as unresolved/contested). `[P/R; CONTESTED]`

### 3.4 Status ledger: autopoiesis/organizational closure

| Claim | Source | Status |
|---|---|---|
| Autopoietic organisation as recursive component-production network realising a boundary | Varela et al. 1974; Maturana 1975 | Established definition `[P]` |
| Reproduction is not constitutive of the living organisation | Varela et al. 1974 | Conceptual claim in the founding paper `[P]`; contested in later literature `[CONTESTED]` |
| Six-point operational key | Varela et al. 1974 | Established criterion `[P]`; point 6 has an exception |
| Minimal autopoiesis model | Varela et al. 1974 | Simulation report `[P]`; requires undocumented chain-based bond inhibition; small-cell only (McMullin 1997, 2004) |
| Catalyst $K$ unproduced; external substrate supplied | Varela et al. 1974; McMullin 2004 | Limitation/supplied seed `[P]` |
| Autopoiesis does not imply adaptivity/agency | Di Paolo 2005 | Established conceptual distinction `[P]` |
| Closure alone does not imply functions; differentiation needed | Mossio et al. 2009 | Conceptual/definitional `[P]` |
| Closure of constraints formalisation | Montévil & Mossio 2015 | Definitional framework `[P]`; empirical measure preliminary `[PROG]` |
| Rosen $(M,R)$ closure requires restricted function sets; autocatalytic set need not be $(M,R)$ | Letelier et al. 2006 | Formal result + counterexample `[P]` |
| Autopoiesis non-computable | Letelier, Marín & Mpodozis 2003; Cárdenas et al. 2010 (proposal) | Contested; inference refuted by McMullin 2004 `[CONTESTED]` |

**Rediscovery / convergence.** Autopoiesis (Maturana/Varela, early 1970s), chemotons (Gánti, early 1970s), $(M,R)$ systems (Rosen, 1958), and autocatalytic sets (Kauffman, 1971/1986) were developed independently, mostly without mutual citation, and all articulate a circular-production/closure intuition (Hordijk & Steel 2018, §2; Hordijk 2019). Modern "organizational closure" (Mossio et al.; Montévil & Mossio) is a refinement/generalisation of autopoietic closure within a constraint-based causal framework. These are convergent reformulations rather than one derivation from another.

---

## 4. Self-reproducing automata and cellular self-replication

### 4.1 Von Neumann–Burks: logical sufficiency, description, and triviality exclusion

**Burks (1969)** `[P]` gives a detailed technical exposition of von Neumann's construction (published posthumously as von Neumann 1966).

- **Space and rule:** 2D infinite array of square cells; 5-cell neighbourhood (cell + 4 orthogonal neighbours); 29 states; deterministic, homogeneous transition function.
- **Logical universality:** for any Turing machine $M$ there is an initially quiescent automaton in the 29-state system that performs the same computation; the cellular space is "logically universal."
- **Construction universality:** a **universal constructor** $A$ has the ability, given a coded description $V(M)$ of an initially quiescent automaton $M$ and tape contents $T(M)$, to construct $M$, attach a tape with contents $T(M)$, and activate $M$. Construction is achieved by a constructing arm that changes cell states; the description is stored as an explicit pattern on a tape.
- **Copier:** a machine $B$ copies descriptions: $(B,d_X)\to d_X$.
- **Combination and self-reproduction:** combining constructor $A$ and copier $B$ into $D$ gives $(D,d_X)\to(X,d_X)$; substituting $D$ for $X$ gives $(D,d_D)\to(D,d_D)$. Self-reproduction is the special case where the description on the tape is that of the constructor itself: the machine executes $V(M)$, constructs $M$, copies $V(M)$ onto $M$'s new tape, and activates $M$. Burks concludes: "In this system, self-reproduction is a special case of construction, and construction and computation are similar activities."
- **Non-triviality condition:** Burks explicitly notes that without a minimal-complexity requirement a trivial 2-state rule ("a cell in state one infects neighbouring cells") would count as self-reproduction. "What is needed is a requirement that the self-reproducing automaton have some minimal complexity. ... We will do it by requiring that the self-reproducing automaton also be a Turing machine." Thus the 29-state system is "computation-universal, construction-universal, and self-reproductive."
- **Restrictions and counterexamples:** the construction covers *initially quiescent* automata; there exist finite configurations that are not constructible (Garden-of-Eden configurations; also non-quiescent configurations such as a sensitised state surrounded by confluent cells). Burks notes that the restriction to quiescent automata is no restriction for computation.
- **Kinematic vs cellular:** in the kinematic model, self-reproduction is a special case of organised motion; in the cellular model, motion is a special case of self-reproduction (copy + destroy). The cellular model has a single primitive (the finite automaton in each cell) rather than the kinematic model's nine element types.
- **Possible-worlds interpretation:** Burks (1969, §12) describes a cellular automaton system as a set of possible worlds: the transition function defines the possible universes generated from possible initial states. `[P]`

**Assessment.** This is a sufficiency theorem for a particular logical organisation, not a necessity theorem: Langton (1984) and later work show universally capable construction is not necessary for self-reproduction. The architecture requires a designer-supplied initial configuration containing the complete description; the dynamics are not shown to produce that configuration spontaneously. The "logical organisation sufficient" framing abstracts away from physical/chemical implementation, energy, error, and environment — exactly the points McMullin (2004) identifies as making von Neumann automata fragile and unsuitable for open-ended evolution in realistic environments. `[P/R]`

### 4.2 Codd and Langton: relaxing universal construction

- **Codd (1968)** reduced the 29-state universal constructor to an **8-state** construction-universal cellular system; self-reproduction is again a special case of universal construction (as summarised by Langton 1984, p. 136) `[R via Langton 1984]`.
- **Langton (1984)** `[P]` explicitly reverses the von Neumann priority: universal construction is *sufficient* for self-reproduction but *not necessary*. Key arguments and definitions:
  - **Passive reproduction counterexample:** in a 2-state 5-neighbour CA with modulo-2 addition, a single "on" cell spreads into five cells; "the initial cell 'got reproduced' by the transition 'physics', rather than by having reproduced itself" (p. 137). This is analogous to Burks's infection counterexample.
  - **Criterion 1 (agency/responsibility):** "we should take the 'self' of 'self-reproduction' seriously, and require of a configuration that the construction of the copy should be actively directed by the configuration itself"; "responsibility for the production of the offspring should reside primarily within the sequences of actions undertaken by the parent structure" (p. 137). "Primarily," not totally: the structure may use the transition function's physics, as molecular reproduction does, but not be merely passively copied by it.
  - **Criterion 2 (two uses of information):** the configuration must treat its stored information in two ways: "interpreted, as instructions to be executed (translation), and uninterpreted, as data to be copied (transcription)" (p. 137). Langton notes that this necessity "resulted from von Neumann's research into the general problem of self-reproduction, independently of the discovery of the actual physical processes" (p. 136) — an explicit rediscovery claim.
  - **The loop:** an 8-state, 5-neighbour CA loop, fitting in a 10 × 15 rectangle, that reproduces itself in 151 time steps. Its description is stored dynamically in cycling signal states around the loop, rather than on a static tape; the loop's body is "an essentially passive interpreter." Langton calls this a reversal of dynamic/static roles relative to von Neumann/Codd. Translation = executing instruction signals at the construction arm; transcription = duplicating signals at T-junctions (p. 143).
  - **Simplicity obtained by weakening generality:** the loop does not have universal construction; signal meanings were altered "at the expense of making them collectively less general" (p. 139).
  - **Colony behaviour:** loops construct offspring to their right, rotate their arm, and eventually attempt to build into occupied space; a loop that encounters another retracts, blocks its own core path with sheath, and its cycling instructions are erased one by one. A growing colony has a reproductive fringe and an empty-loop core "much like the growth of a coral reef"; in an infinite array it would grow indefinitely, but in finite space it generates dead loops. Identical loops behave differently depending on local loop density.
- **Assessment.** Langton's criteria are philosophical/engineering criteria, not a formal definition; his loop is a hand-designed initial configuration in a hand-designed CA. It is a genuine existence demonstration of non-universal self-reproduction and of the transcription/translation dual use of information, and an important statement of the "active vs passive" problem. It does not show spontaneous emergence of the loop from a homogeneous initial condition; the loop is supplied. `[P]`

### 4.3 Sayama: structural dissolution and the evoloop

**Sayama (1998)** `[P-abs]` adds a dissolving state `8` to Langton's loop (SDSR loop) so the structure can dissolve itself under difficult conditions (e.g. shortage of space). The stated aim is that "disappearance of a subsystem" induces "dynamically-stable and potentially evolvable behavior into the colony of SDSR loops." This addresses a key failure of Langton's loop: without a death/dissolution mechanism, the colony clogs and dies passively rather than sustaining a turnover of structures.

**Sayama (1999)** `[P]` introduces the **evoloop**: a deterministic 9-state, 5-neighbour CA built by enhancing the "adaptability" of the SDSR loop's self-reproduction rules (a manual reconstruction of six phases: lengthen arm, turn, bond, dissolve umbilical cord, germinate sprout, lengthen sprout) plus a slight initial-structure modification.

Reported results `[P]`:

- No stochastic mutation is used; variation arises through direct interaction of phenotypes (collisions of loops, crashes into debris), which can alter arm length and hence offspring structure.
- In finite spaces (199×199 to 201×201, periodic boundaries, 50,000 updates), the population "gradually evolved toward the smallest ones" (species 4), with smaller loops selected for faster self-reproduction.
- The author claims this is "the first to realize an evolutionary process of self-replicators through both variation and natural selection in a CA space."
- An observer CA (a 2-state rule: an active site remains iff it has exactly two active neighbours) is used to detect living loops; the author notes this observer still makes errors (cannot exclude dead square sheaths; double-counts loops with two squares).

Explicit limitations `[P]`:

- The fitness landscape is fixed: evoloops "merely adapt to a physical environment — a static space composed of a fixed number of finite sites"; they have "no ability to interact with each other in a functional way so that they cannot build complex relations by altering mutual fitness landscapes." No symbiosis or punctuated equilibrium was observed.
- Evolution is toward a pre-existing smallest species; larger species sometimes exterminate an emergent smaller one due to local unpredictable conditions.
- The "adaptability" of the rules was manually engineered; the author says the rules have "no explicit mechanism for evolution; they are merely composed of phases necessary for self-reproduction," but the six phases and their generalizations were designed by the author. The initial ancestral loop is supplied.

**Assessment.** This is a stronger existence demonstration of variation + selection in a deterministic CA than Langton's loop, and a useful counterexample to the claim that stochastic mutation is required for evolutionary dynamics. It is not evidence for unbounded cumulative organization (the attractor is the smallest loop; no new functional levels), and it is not a rootless homogeneous origin (ancestral loop supplied). It shows the value of adding a dissolution/death channel, which the program's "decay and repair closure" lane should note. `[P]`

### 4.4 Algorithmic-information reconstruction of self-reproduction (preprint)

**Doubrovinski (2026)**, arXiv:2611.31293 `[PRE]`, proposes a definition of self-reproduction in cellular automata using algorithmic information and interventions. This is directly relevant to the program's concerns about trivial copying, observation, and supplied rule information. Key content as read:

- **Copy identification:** copies of an object are identified by the algorithmic information they share with it (conditional Kolmogorov complexity).
- **Code vs machine:** identified by perturbations: changes to the code are inherited by the offspring; changes to the machine are not, because the offspring's machine is rebuilt from the code.
- **Definition 7 (self-reproduction):** a parent $A = T \sqcup M$ in a finite configuration is a $(c,k)$-self-reproducer if:
  - (S1) **proliferation:** $A$ $k$-proliferates (copies occur arbitrarily many times);
  - (S2) **heritability:** $T \sqcup M$ is a $k$-heritability decomposition;
  - (S3) **genotype determines phenotype:** $K(m \mid \langle \phi, A, \gamma\rangle) \le c$ (the machine can be decoded from the code up to $c$ bits);
  - (S4) **agency:** after removing the machine, the code does not proliferate.
- **Exclusions (Proposition 10):** (i) the infection automaton (a state spreads to neighbours) has no self-reproducer for any decomposition; (ii) in the parity rule (a rule that copies every pattern; Proposition 9), no parent is a self-reproducer (S4 fails) for any decomposition and any $k\ge k_0$.
- **Necessity results:** Proposition 12 constructs two generational systems $R_1,R_2$ with identical observed runs, one where the machine is rebuilt from the tape and one where it is copied from the parent; hence **any criterion computed from the observed run alone**, including all algorithmic-information quantities, assigns the same value and cannot distinguish construction from copying. Interventions are necessary. Proposition 13 constructs a family of rules $R_w$ whose runs are isomorphic and whose productive machine is determined by the rule $w$; count-based, rarity-based, and unconditional-complexity criteria attribute to the object information supplied by the rule, while conditional complexity given the rule is $O(1)$. Thus both interventions and rule-relative information are needed.
- **Measures of amount:** Definition 8 (algorithmic amount $\nu_k$: complexity, given the rule, of the simplest machine variant that can stand in for the parent's machine) and Definition 9 (certified amount $\nu_T$: length of the shortest proof in a fixed formal theory $T$ that some machinery can stand in for the parent's machine). Remark 7: $\nu_k$ is vulnerable to exhaustive search and Chaitin incompleteness; Remark 8/Proposition 11: $\nu_T$ has decidable upper bounds and no finite-search shortcut; Remark 9: $\nu_T$ is relative to a fixed theory, with no strong cross-theory invariance.
- **Von Neumann–Burks:** Proposition 14 reduces "the definition includes the von Neumann–Burks construction" to explicit hypotheses (H1)–(H3); Conjecture 1 asserts there is a complete implementation satisfying them. This is explicitly a conjecture, not a proof.
- **Additional results:** Theorem 5 argues conditional Kolmogorov complexity is (up to logarithmic terms) the only effective notion of "determination up to $k$ bits" compatible with counting and re-encoding charges; separate weak dependence on each argument implies joint weak dependence only non-effectively (halting-problem loss).

**Status and caveats.** This is a preprint from November 2026, not peer reviewed; the author declares substantial AI assistance in drafting and proof development. The key qualitative definition and the impossibility-of-run-only-criteria results are the most relevant for the program, but they should be treated as provisional until independently checked. The paper's own Remark 7 concedes that its algorithmic measure is limited by search and unprovability; its certified measure depends on the chosen theory. The paper does not establish spontaneous emergence of a self-reproducer — only how to define/test self-reproduction once given a configuration and rule. `[PRE; P]`

### 4.5 Status ledger: self-reproducing automata

| Result | Source | Status |
|---|---|---|
| Existence of a computation-universal, construction-universal, self-reproducing 29-state 2D CA | von Neumann 1966; Burks 1969 | Established construction `[P]` |
| Self-reproduction as special case of universal construction | von Neumann/Burks | Established for that architecture `[P]`; not necessary (Langton 1984) |
| 8-state construction-universal CA | Codd 1968 | Established (via Langton 1984) `[R]` |
| Universal construction is sufficient but not necessary for self-reproduction | Langton 1984 | Established by explicit non-universal loop `[P]` |
| Transcription + translation criterion; active vs passive reproduction | Langton 1984 | Criteria, not formal theorem `[P]` |
| Non-universal self-reproducing loop (8-state, 5-neighbour, 151 steps) | Langton 1984 | Simulation/existence `[P]` |
| Structural dissolution enables sustained dynamics/evolvability potential | Sayama 1998 | Simulation report `[P-abs]` |
| Evoloop: variation + selection toward smaller loops | Sayama 1999 | Simulation result in finite space `[P]`; hand-tuned rules, fixed fitness landscape |
| Rule-relative + intervention-based definition excluding trivial copying | Doubrovinski 2026 | Preprint `[PRE]`; provisional |
| No run-only criterion distinguishes built vs copied; rule-relative info needed | Doubrovinski 2026 | Preprint propositions `[PRE]` |

**Rediscovery.** The active/passive distinction and the need for a description that is both interpreted and copied are already explicit in von Neumann/Burks (1969) and are re-derived by Langton (1984). The "trivial copying" problem is not a modern discovery; it is the founding problem of the field. Doubrovinski's contribution is a proposed formal, intervention-based criterion for it.

---

## 5. Autocatalytic sets and origin-of-life organisation

### 5.1 Eigen & Schuster (1977): hypercycles, quasi-species, and the error threshold

**Eigen & Schuster (1977, Part A)** `[P]` analyse molecular self-organisation as Darwinian selection under far-from-equilibrium conditions. Their **necessary prerequisites** for a Darwinian system (pp. 547–548):

1. **Metabolism:** formation and degradation of molecular species must be independent and spontaneous (driven by positive affinities); the system must be maintained far from equilibrium by continuous entropy production.
2. **Self-reproduction:** competing structures must have inherent autocatalytic ability to instruct their own synthesis; self-copying is required to conserve accumulated information.
3. **Mutability:** finite-temperature copying has a limited fidelity; copying errors are the main source of new information and are logically required for evolution.

They formulate selection equations, decompose the population into **quasi-species** (organised distributions of error copies around a dominant sequence), and derive an **error threshold**: for a given replication fidelity, there is a maximum information content ($V_{\max}$) beyond which the quasi-species distribution becomes unstable and information is lost. The **hypercycle** is introduced as a cyclic arrangement in which self-replicating units also catalyse the replication of the next member, proposed as a way to overcome the error threshold by cooperation and to integrate more information.

**Qualifications.** Hordijk & Steel (2018) report that, as far as they are aware, "there are no published experimental chemical examples of hypercycles" `[R]`. They also stress that a hypercycle is a special, restricted subclass of autocatalytic sets: in a hypercycle each member is an autocatalytic self-replicator and also heterocatalytically aids the next; in a general autocatalytic set "no molecule need catalyze its own formation" (Kauffman 1971; quoted in Hordijk 2019, p. 16) `[R]`. Vasas et al. (2010, p. 1474) note that Eigen in 1971 discarded autocatalytic sets of proteins because they lacked inheritance (a mutant protein cannot be systematically reproduced when lost) — a historical reason why the autocatalytic-set and hypercycle lineages developed with different emphases `[P]`.

### 5.2 Kauffman, Farmer & Packard: collective autocatalysis and percolation

**Kauffman (1986, JTB 119:1–24)** `[P-abs/metadata; claims verified from the companion OLEB presentation and later reviews]` and the companion two-page presentation **Kauffman, Farmer & Packard (1986, OLEB 16:446–447)** `[P]` propose that collectively autocatalytic sets may be a self-organising property of sufficiently complex peptide systems.

Model and assumptions (from the OLEB presentation `[P]`):

- Consider amino acid monomer and polymer species up to a maximum length $M$; include "legitimate" end-condensation, cleavage and transpeptidation exchange reactions.
- Form a directed reaction graph: arrows from smaller fragments to larger condensation products, reverse arrows for cleavage.
- Assume an arbitrary polypeptide has a fixed *a priori* probability of catalysing any arbitrary legitimate reaction; assign to each polypeptide those reactions it catalyses.
- The existence of a reflexively autocatalytic subset becomes a **percolation problem** on this reaction graph.
- Claim: "Because, as $M$ increases, the ratio of reactions among the possible polypeptides to polypeptides rises rapidly, the existence of such autocatalytic subsets is assured for any fixed probability of catalysis" `[P, p. 446]`.
- Other claims: a "minimal critical complexity"; "supracritical autocatalytic systems" above threshold whose catalysed set grows without bounds; finite systems due to inflow/outflow; "parallel selection" for peptides catalysing connected reaction sequences; "self organising collective property of critically complex protein systems" `[P]`.

**Farmer, Kauffman & Packard (1986, Physica D 22:50–67)** `[R/abstract]` study autocatalytic replication of polymers with catalysed cleavage and condensation, finding autocatalytic networks and abundant larger polymers from sufficiently diverse starting materials.

**Qualifications.** The percolation result is about the *existence of a structural autocatalytic subset* under a random catalysis assumption; it does not establish a dynamical steady state with realistic kinetics, concentrations, side reactions, membrane/boundary, or heredity/evolvability. Kauffman's own papers call this the first member of a "new universality class" and an "idealized hypothesis"; the later RAF literature formalises and tests the structural claim while emphasising its limits `[P/R]`.

### 5.3 Gánti's chemoton

**Gánti (1971 Hungarian; 1975 English chemoton paper; 2003 English books)** `[R via Griesemer 2015; Hordijk & Steel 2018]` proposed a minimal chemical automaton, the **chemoton**, as the simplest organisation satisfying his "life criteria":

- **MET:** an autocatalytic metabolic network of monomers, running on the energetic difference between food input and waste output, playing an equilibrating role.
- **GEN:** a genetic polymeric material undergoing template replication.
- **MEM:** a membrane composed of components synthesised from products of the metabolic network and the genetic cycle.
- The three subsystems must be **stoichiometrically coupled**; Gánti's cycle stoichiometry distinguishes an "AND" (conjunctive) coupling, which gives a stoichiometrically determinate super-system, from an "OR" coupling, which is indeterminate because one cycle can turn an arbitrary multiple of times relative to the others (Griesemer 2015, p. 24).
- **Absolute life criteria** (for being alive at a moment): (1) inherent unity; (2) metabolism; (3) dynamic/inherent stability of organisation under matter turnover; (4) component subsystems carrying "surplus information" of potential use to the system; (5) regulated and controlled processes maintaining the system and enabling development/evolution. **Potential life criteria** (for a persistent living world): growth, multiplication, hereditary change, evolution, mortality.
- Gánti argued von Neumann's solid-state automaton cannot satisfy his life criteria because of its geometrical constraints; only fluid-state chemical automata could. `[R]`

**Qualifications.** Griesemer (2015) `[P]` argues that the chemoton is best read as a heuristic engineering idealisation, not a literal definition of life: the model omits membrane semi-permeability (needed to retain core molecules while taking up food/excreting waste) and side reactions, so "no chemical system having only chemoton organization without further properties could actually live"; he nonetheless defends its value as a constructive theoretical model. Hordijk & Steel (2018) note "a chemoton is generally considered to be too complex to serve as a plausible model for the origin of life" and "there appear to be no published experimental chemical examples of chemotons" `[R]`. The chemoton nevertheless remains the clearest early statement that a minimal self-maintaining organisation needs *both* a metabolic closure *and* a template/genetic subsystem *and* a self-produced boundary, stoichiometrically linked.

### 5.4 RAF theory

**Primitive definitions.** A catalytic reaction system (CRS) is a tuple $Q=(X,R,C)$ with molecule types $X$, reactions $R$, catalysis relation $C\subseteq X\times R$, and a food set $F\subseteq X$ (Steel & Hordijk 2018, §1.1 `[P]`). For $R'\subseteq R$ and $X'\subseteq X$, the closure $\mathrm{cl}_{R'}(X')$ is the minimal set containing $X'$ and closed under reactions in $R'$. A non-empty $R'\subseteq R$ is a **RAF** if:

- **Reflexively autocatalytic (RA):** for every $r\in R'$, there is at least one $x\in \mathrm{cl}_{R'}(F)$ with $(x,r)\in C$;
- **F-generated:** all reactants of reactions in $R'$ lie in $\mathrm{cl}_{R'}(F)$.

The simpler review phrasing is: each reaction is catalysed by a molecule produced by $R'$ or present in $F$, and all reactants can be built from $F$ using only reactions in $R'$ (Hordijk & Steel 2018, §4 `[P]`).

**Established RAF results** (Steel & Hordijk 2018 `[P]`; Hordijk & Steel 2018 `[P]`; Hordijk & Steel 2004 `[R]`):

- If any RAF exists, there is a unique **maximal RAF (maxRAF)**, containing all other RAFs, and it can be found in polynomial time by iterative pruning (Hordijk & Steel 2004).
- RAFs form a poset under inclusion; minimal elements are **irreducible RAFs (irrRAFs)**; finding irrRAFs is polynomial but enumerating them can be exponential.
- A **closed RAF** is one that contains all reactions that can proceed catalysed given its molecules; closed RAFs correspond to "organizations" in chemical organization theory (Dittrich & Speroni di Fenizio 2007; Hordijk et al. 2018) `[R]`. Closed RAFs are the dynamically relevant stable states; non-closed RAFs are transient, and moving between closed RAFs requires at least one spontaneous (uncatalysed) reaction.
- **Constructively autocatalytic F-generated (CAF)** sets require catalysts to be available immediately; every CAF is a RAF, but CAFs require much higher catalysis levels and provide little compositional variety (the maxCAF is the only closed CAF). **Pseudo-RAFs** are weaker (may not be food-generated).
- **Threshold results:** in Kauffman's binary polymer model, the probability of a RAF undergoes a sharp transition from 0 to 1 as the expected number of reactions catalysed per molecule passes a threshold. The threshold grows logarithmically with CRS size (linearly with maximum polymer length). For moderate-sized instances ($10^3$–$10^6$ reactions), simulations indicate each molecule need catalyse roughly 1–2 reactions on average. Small RAFs are unlikely near threshold in the homogeneous model, but appear under heterogeneous catalysis distributions. (Hordijk & Steel 2018, §5; Steel & Hordijk 2018.)
- **Experimental and empirical support:** autocatalytic sets have been realised experimentally with two mutually catalytic nucleotides, a nine-peptide network, and a 16-ribozyme network; a RAF (using cofactors as catalysts) was found in the *E. coli* metabolic network (Hordijk & Steel 2018, §4–6; Sousa et al. 2015, as cited) `[R/P]`.
- **Necessary but not sufficient:** "autocatalytic sets are a necessary (although not sufficient) condition for life-like behavior" (Hordijk & Steel 2018, abstract/conclusions) `[P]`. **Assessment:** a RAF is a structural possibility; it is not by itself a dynamical guarantee that the chemistry will run, concentrate, or persist.
- **Boundaries:** Hordijk & Steel (2015) `[P]` incorporate a boundary into RAF theory by treating a boundary aggregate as an additional catalyst for reactions inside it; this yields "higher-level" RAFs composed of subRAFs and a mechanism for possible evolvability. They state two necessary conditions for evolvability of autocatalytic sets: a large enough number of viable cores (irrRAFs) and their existence in various combinations within compartments. Their construction is an illustrative model, not a real chemical system.
- **Applications beyond chemistry:** ecosystems, economy, cognition are proposed as RAF applications by analogy (Hordijk & Steel 2018, §7; Hordijk 2019) `[P/R]`; these are analogies, not established biological results.

**Status.** RAF theory is the most mathematically developed of the self-maintaining-network frameworks: precise definitions, polynomial algorithms, threshold theorems for random models, and a correspondence with chemical organization theory. It is explicitly a *structural* theory; it is not a dynamical theory of spontaneous organisation under endogenous schedules.

### 5.5 Limits and counterexamples

- **Vasas, Szathmáry & Santos (2010)** `[P]` test the evolvability of "compositional genomes"/composomes in the GARD model (Segré & Lancet). They derive an Eigen equation for compositional assemblies and show:
  - Many off-diagonal mutation rates are as large as or larger than diagonal self-replication terms, because growth and splitting mix compositions.
  - "Heredity" reflects hidden quasi-compartmentalisation of the log-normal catalysis matrix, not accurate template-like replication.
  - Imposing selection on a target composition has at most negligible effects: for target $\eta^{10}_{124}$ (rank 196/220), relative selective advantage 1.00715 and frequency increase 20.6%; for target $\eta^{10}_{98}$ (rank 5), eigenvalue ratio 1.24071 but frequency increase only 3.6%, with the top 24 rankings unchanged. A Moran process with $N_G=100$, $K=1500$ assemblies gives trajectories almost identical to background.
  - Conclusion: "compositional assemblies do not evolve" in the Darwinian sense; compositional replication is "so inaccurate that fitter compositional genomes cannot be maintained by selection." They caution against metabolism-first scenarios, while allowing that ancient metabolic systems could have provided a stable habitat for later polymer replicators.
  - Important caveats: they say "if (and what a big IF) there can be ... distinct, organizationally different, alternative autocatalytic cycles/networks ... then these can also compete with each other and undergo some Darwinian evolution"; and "open-endedness is based on the appropriate combinatorial properties of the generative system ... [which] does not imply selectability: large chemical systems may be open-ended without evolving and, conversely, systems with limited heredity could potentially evolve without being open-ended." So this is a model-specific negative result, not a general impossibility theorem for all self-sustaining networks. `[P]`
- **Hordijk & Steel (2018)** explicitly state the necessary-but-not-sufficient status and note that RAF existence is a structural possibility, not proof of dynamical persistence `[P]`.
- **Letelier et al. (2006)** show that an autocatalytic set need not be an $(M,R)$ system with organizational invariance `[P]`; these are different closure concepts.
- **McMullin (1997/2004)** distinguishes autopoiesis from a collectively autocatalytic set by the requirement of self-generated individuation/boundary; RAF theory without an added boundary does not satisfy autopoiesis `[P/R]`.

### 5.6 Status ledger: autocatalytic sets and origin-of-life organisation

| Claim | Source | Status |
|---|---|---|
| Quasi-species, error threshold, hypercycle | Eigen & Schuster 1977 | Established formal analysis `[P]`; no experimental hypercycle `[R]` |
| Collective autocatalysis as percolation threshold in random peptide models | Kauffman 1986; Kauffman, Farmer & Packard 1986 | Established in the idealised model `[P/R]`; does not establish dynamics or life |
| Chemoton as three stoichiometrically coupled autocatalytic subsystems | Gánti 1971/2003 | Formal idealisation `[R]`; no empirical chemoton; incomplete for real chemistry (Griesemer 2015) `[P]` |
| RAF definition, maxRAF uniqueness, polynomial maxRAF algorithm | Hordijk & Steel 2004 | Established `[R]`; formalised in Steel & Hordijk 2018 `[P]` |
| RAF threshold ~1–2 catalyses/molecule in binary polymer model; logarithmic scaling | Hordijk & Steel 2018; Steel & Hordijk 2018 | Established model result `[P]` |
| RAFs necessary but not sufficient for life-like behaviour | Hordijk & Steel 2018 | Authors' assessment `[P]`; structural vs dynamical gap |
| Closed RAF ↔ chemical organization | Hordijk et al. 2018 | Established formal correspondence `[R]` |
| Boundary incorporated as catalyst; higher-level RAFs | Hordijk & Steel 2015 | Illustrative formal construction `[P]` |
| GARD compositional assemblies lack evolvability | Vasas et al. 2010 | Model-specific negative result `[P]`; not general |
| Autocatalytic set need not be $(M,R)$ organizationally invariant | Letelier et al. 2006 | Counterexample `[P]` |

**Rediscovery/convergence.** Autocatalytic sets, hypercycles, chemotons, autopoiesis and $(M,R)$ systems are independent formulations of production closure (Hordijk & Steel 2018; Hordijk 2019). Chemical organization theory's "organizations" are formally related to closed RAFs (Hordijk et al. 2018), and Hordijk & Steel (2015) propose RAF theory as a unifying formal basis that can represent (parts of) the other models. The "autocatalytic set" idea itself is a rediscovery/formalisation of the older intuition that life is a collectively self-producing chemical network.

---

## 6. Algorithmic information, individuality, and selection

### 6.1 Krakauer et al.: the information theory of individuality

**Krakauer, Bertschinger, Olbrich, Ay & Flack (2014, arXiv:1412.2447; published 2020 in *Theory in Biosciences* 139:209–223)** `[P]` propose to detect individuals as bounded, ongoing information-processing units from time-series measurements. Their framework:

- **Informational individual:** for a discrete stochastic dynamical system partitioned into system state $S_n$ and environment $E_n$, the predictability of the next system state is
  $$I(S_n,E_n; S_{n+1}) = H(S_{n+1}) - H(S_{n+1}\mid S_n,E_n).$$
- Decomposing:
  $$I(S_n,E_n; S_{n+1}) = I(S_{n+1};S_n) + I(S_{n+1};E_n\mid S_n) = I(S_{n+1};E_n) + I(S_{n+1};S_n\mid E_n).$$
- **Genomic determination / autonomy $A^*$:** $A^* = I(S_{n+1};S_n)$ ("how much the system's own past predicts its future"); the remaining environmental influence $nC = I(S_{n+1};E_n\mid S_n)$ is **non-closure**. "When this information flow vanishes, a system can be said to be informationally closed."
- **Environmental determination / autonomy $A$:** $A = I(S_{n+1};S_n\mid E_n)$; the environmental term is $I(S_{n+1};E_n)$.
- **Identity:** $A^* + nC = A + I(S_{n+1};E_n)$; **non-trivial informational closure** $NTIC = A^* - A = I(S_{n+1};E_n) - nC$. $A^*<A$ is possible (synergy, e.g. XOR).
- **Sufficiency and closure:** sufficiency is $I(S_{n+1};S_{n-1}\mid S_n)=0$; informational closure ($nC=0$) **implies sufficiency** (under their Markov assumptions). Thus closure is "a stronger notion than sufficiency."
- **Boundary algorithm:** expand the candidate system by $\Delta S$; autonomy increases or stays constant with system size (they prove both $A$ and $A^*$ "can only grow or stay constant with increasing system size, but they can never decrease"); non-closure decreases if the newly internalised flow exceeds the newly included environmental flow. The proposed rule: expand until further addition no longer improves prediction; the individual is "the largest set of processes which upon further addition is no better at predicting its future than the previous largest set."
- **Interpretation:** individuals are "ongoing, bounded information processing units rather than lists of static features or conventional replication-based definitions"; individuality is continuous and nested; "the extent to which we find evidence of individuality becomes a measure of the action of an evolutionary or adaptive process."

**Explicit caveats and limitations** `[P]`:

- The choice of information theory "forfeits mechanism"; the theory "has nothing to say about mechanism."
- The authors assume consistent time-series measurements in an appropriate coordinate frame and biologically meaningful time scales; the choice of partition, variables, and time scale is left to the algorithm but is not solved in advance.
- "The robustness requirement": they require error-correcting/homeostatic mechanisms for a full biological individual, but the information-theoretic measures themselves do not establish them.
- "The levels of selection": Price-equation partitions depend on the chosen partition; the informational method could supply partitions but does not solve levels-of-selection questions.
- They explicitly "neglect... those mechanisms that make heredity possible in the first place" and "have not provided any mechanisms that might generate a time series with appropriate values."
- They note that the equations are formal identities once the partition is given; the interpretative content is in treating predictive information as individuality.

**Assessment (important for the program).** Two structural features matter for measurement design:

1. **Monotonicity under inclusion.** Since conditional mutual informations are non-negative, both autonomy measures are monotone non-decreasing as the candidate system is enlarged. An "autonomy-maximising" boundary criterion is therefore one-sided: it can trivially reward adding variables. A cost/normalisation or an explicit penalty for system size is needed if the measure is to be used as an organization measure rather than a predictor. This is a general caution for the program's own "organization measures" (avoid single scalars that reward larger systems or noisy complexity).
2. **Prediction is not production.** $A^*$ and $nC$ are predictive-information quantities; they do not identify causal production, self-maintenance, repair, or closure in the autopoietic/RAF sense. A system can be informationally closed without being autopoietic, and an autopoietic system may require high $nC$ if its environment supplies matter/energy unpredictably. The program should treat informational individuality as a complementary, intervention-sensitive observable, not as a substitute for closure/repair criteria.

### 6.2 Walker & Davies (2013): algorithmic origins of life

**Walker & Davies (2013)** `[P; PROG]` propose that the origin of life is best understood as a transition in causal structure in which information gains top-down causal control over the matter that instantiates it. Their key distinctions:

- **Trivial vs non-trivial replicators:** crystals, viruses, computer viruses, non-enzymatic template replicators, lipid composomes and Penrose blocks are "trivial replicators" that process information only passively; a non-trivial replicator (e.g. a von Neumann universal constructor with a description) treats information both as instructions and as data, and can construct any member of a universality class.
- **Algorithmic information:** they say algorithmic information is the Shannon information contained in the shortest algorithm specifying the system, and assert that "a non-trivial replicator is algorithmically incompressible and requires an algorithm, or instruction set, of complexity comparable to the system it describes (or creates)." They also say "trivial self-replicating systems can only access one instructional mode ... and as such are capable of only passive information handling."
- **Algorithmic takeover:** the origin of life is a transition from trivial to non-trivial replication, requiring a physical separation of the algorithm from the mechanism that implements it; they argue a purely monomolecular RNA world falls short because it cannot separate information from control.
- **Causal structure:** "the onset of distributed information control" and "top-down causation" (the system as a whole constraining subsystems) is proposed as a more precise definition of life's origin than Darwinian evolution or autocatalytic sets alone. They propose transfer entropy or integrated information ($\phi$) as possible measures.
- **Explicitly open:** "How this transition occurs remains an open question." They concede analogies and the mapping to von Neumann automata are loose (e.g. the ribosome is not included in the universality class it operates on; the algorithm for building an organism is delocalised, not a simple digital tape).

**Critical assessment.** This is a valuable conceptual framework but not a formal theory. The claim that non-trivial replicators are algorithmically incompressible is not proven in the paper and is prima facie in tension with the fact that a universal constructor's description can be highly compressible (e.g. a short program generating a large constructor's description). Their "precise point of transition may be undecidable in the logical sense" is a speculative implication. Doubrovinski (2026, preprint) is a more rigorous attempt to make the copying/self-construction distinction algorithmic-information-theoretic; he explicitly notes that "information relative to the rule" and interventions are needed, and that unconditional algorithmic complexity can attribute to the object information supplied by the rule. `[P/PRE; PROG]`

### 6.3 Assembly theory and its critics (contested)

**Sharma et al. (2023)** `[P-partial]` define **assembly theory (AT)**: objects are defined by their possible formation histories in an assembly space; the **assembly index** is the number of steps on a minimal construction path; **assembly** $A$ is a function of the copy number and assembly indices of observed objects, proposed to capture "the degree of causation required to produce a given ensemble of objects" and to quantify selection "without having to prespecify individuals or units of selection." They explicitly frame objects as showing "evidence of selection, within well-defined boundaries of individuals or selected units" and claim AT can explain novelty generation and selection at the chemical scale. `[P-partial; claim PROG]`

**Critiques** `[P/CONTESTED]`:

- **Uthamacumaran, Abrahão, Kiani & Zenil (2024)** `[P]` argue that the assembly index is formally equivalent to a compression scheme (a member of the LZ family), performs no better than simple statistical compression indexes on their tests, and fails to capture high-level causality beyond non-trivial statistical repetitions. They call the broader claims (life detection, explaining selection/evolution, unifying physics and biology) overstated.
- **Jaeger (2024)** `[P-abs]` argues that AT uses "selection" much more broadly than Darwinian natural selection; biased production may be mistaken for selection.
- **Lynch (2025)** `[P-abs/snippet]` similarly criticises the conflation of mutation bias, natural selection, and drift.

**Assessment.** AT is a live contested programme, not an established measure of selection or individuality. It is useful for this review mainly as a cautionary boundary case: an index can be computable, intuitive, and empirically discriminating yet fail to identify the causal process (selection/construction) that its interpretation invokes. It reinforces the program's requirement to separate observable/interventional distinctions from the causal process, and not to accept a single scalar ("assembly" or "complexity") as evidence of organization. `[CONTESTED]`

### 6.4 Status ledger: algorithmic information and individuality

| Claim | Source | Status |
|---|---|---|
| Predictive-information decomposition $A^*+nC=A+I(S;E)$ and closure⇒sufficiency | Krakauer et al. 2014/2020 | Formal identities under stated definitions `[P]` |
| Autonomy measures monotone under system enlargement | Krakauer et al. 2014/2020 | Formal consequence `[P]` |
| Individuality as predictive-information unit; boundary algorithm | Krakauer et al. 2014/2020 | Proposal/heuristic `[P; PROG]`; depends on partition/time scale |
| Origin of life as onset of top-down informational control; trivial vs non-trivial replication | Walker & Davies 2013 | Programmatic hypothesis `[P; PROG]`; not formalised |
| Chaitin-based impossibility of unbounded novelty detection | Holloway & Marks 2018 | Established theorem `[P]`; assumes consistency; does not deny novelty occurrence |
| Assembly index/copy-number measure of selection | Sharma et al. 2023 | Contested `[CONTESTED]`; critiques `[P]` |
| Conditional Kolmogorov complexity as canonical determination measure; intervention-based self-reproduction definition | Doubrovinski 2026 | Preprint `[PRE]`; provisional |

---

## 7. Cross-cutting audit: established, rediscovery, and new

### 7.1 Established (formal results, constructions, or reproducible model facts)

- Autopoiesis definition and six-point operational key (Varela et al. 1974; Maturana 1975) `[P]`.
- Existence of a computation-universal, construction-universal, self-reproducing 29-state 2D CA (von Neumann/Burks) `[P]`; 8-state construction-universal CA (Codd) `[R]`.
- Existence of a non-universal self-reproducing loop (Langton 1984) `[P]`; structural dissolution and evoloop selection in a 9-state 5-neighbour deterministic CA (Sayama 1998, 1999) `[P/P-abs]`.
- RAF definitions, unique maxRAF, polynomial maxRAF algorithm (Hordijk & Steel 2004) `[R]`; RAF threshold results in random polymer models (Hordijk & Steel 2018; Steel & Hordijk 2018) `[P]`.
- Eigen–Schuster quasi-species/error-threshold formalism (1977) `[P]`.
- GARD compositional assemblies lack evolvability in the tested model (Vasas et al. 2010) `[P]`.
- Letelier et al.'s (2006) clarification that Rosen's central result requires restricted function sets and that autocatalytic sets need not be organisationally invariant $(M,R)$ systems `[P]`.
- Krakauer et al.'s information identities and monotonicity result `[P]`.
- Holloway & Marks's Chaitin-based impossibility of unbounded novelty detection `[P]`.
- Chemical-organization ↔ closed-RAF correspondence (Hordijk et al. 2018) `[R]`.

### 7.2 Rediscovery / convergent reformulation

- The core closure intuition appears independently in autopoiesis (Maturana/Varela), $(M,R)$ systems (Rosen 1958), chemotons (Gánti 1971), and autocatalytic sets (Kauffman 1971/1986); Hordijk & Steel (2018) and Hordijk (2019) explicitly document the independent lineages `[P/R]`.
- Langton's "transcription + translation" criterion is explicitly credited by him to von Neumann's logical analysis, rediscovered independently of molecular biology (Langton 1984, p. 136) `[P]`.
- Modern "organizational closure" (Mossio et al. 2009; Montévil & Mossio 2015) is a refinement/generalisation of autopoietic closure; its debt to Varela/Maturana, Rosen, Gánti, Kauffman is acknowledged `[P]`.
- The "trivial copying" worry recurs from Burks (infection cell) → Langton (modulo-2) → Doubrovinski (parity rule); it is a persistent rediscovery, not a new problem `[P/PRE]`.
- Sayama's evoloop explicitly builds on Langton's loop and claims to be the first to realise variation + natural selection in a CA; whether it is "first" is a historical claim by the author, not independently verified here `[P]`.

### 7.3 New in the reviewed literature (source-specific contributions)

- Varela et al.'s autopoietic model and six-point key (1974) were historically new `[P]`.
- Von Neumann/Burks's universal-constructor + copier architecture (published 1966) was historically new `[P via Burks]`.
- Langton's non-universal loop and active/passive criteria (1984) were new `[P]`.
- Sayama's SDSR/evoloop (1998/1999) were new model constructions `[P/P-abs]`.
- Kauffman's collective autocatalysis percolation analysis (1986) was new `[P/R]`.
- Hordijk & Steel's RAF algorithm (2004) was a new formalisation/algorithm `[R]`.
- Vasas et al.'s negative evolvability result (2010) was new `[P]`.
- Mossio et al.'s organizational account of functions (2009) and Montévil & Mossio's closure-of-constraints formalisation (2015) were new `[P]`.
- Krakauer et al.'s informational individuality measures and boundary algorithm (2014/2020) were new `[P]`.
- Holloway & Marks's application of Chaitin's theorem to unbounded novelty detection (2018) was a new application `[P]`.
- Doubrovinski's intervention-based algorithmic definition (2026) is new `[PRE]`.
- Assembly theory (2023) claims new results; contested `[CONTESTED]`.

### 7.4 Not found in the reviewed literature (potential program contributions; global novelty not claimed)

Within the sources read for this note (snapshot 2026-12-31), I did **not** find:

1. An explicit seven-level hierarchy of planner-achievable / legally reachable / typical endogenous / fair-schedule robust / self-maintaining / self-enabling / unbounded cumulative levels, with proven implications and counterexamples among them.
2. A formal quantity of **scheduler information** or an analysis of causal-equivalence classes of schedules in these models. The models use synchronous CA update or well-mixed ODE/Gillespie kinetics; schedule is not a controlled variable.
3. The specific path-6 schedule-dependence phenomenon (only 10/80 enabled disruption-free five-event schedules reach the goal; all 160 six-event schedules terminal without disruption).
4. A rootless, homogeneous, decay-and-repair-closed model of spontaneous organization without supplied potential connectivity, supplied catalyst seeds, or hand-designed initial loops.
5. An endogenous-time causal geometry inferred from self-maintenance requirements, with comparison between geometric and non-geometric low-diameter networks.
6. A representation-invariant, unbounded cumulative-capacity measure that is not a site/event count and does not reward static or noisy behavior.

**Assessment.** These are candidate contributions only. Each has predecessors in the literature (for item 1: autopoiesis vs reproduction vs evolution; for item 2: von Neumann's synchronous CA; for item 4: Varela's model; for item 5: ALife spatial models; for item 6: Bedau's supple adaptation, Banzhaf's open-endedness, Krakauer's autonomy). The program must still compare against adjacent literatures (distributed computing, interacting particle systems, causal sets, causal emergence, algorithmic information dynamics) before claiming novelty.

---

## 8. Mapping to the seven levels

The following table is an assessment of what the reviewed literature supplies for each level. It is a map of *existing evidence and gaps*, not a claim that the seven levels form a total order.

| Level | Literature supply | Established / rediscovered | Key gap or counterexample |
|---|---|---|---|
| **1. Planner-achievable** | von Neumann/Burks universal constructor; Codd; Langton loop; Sayama evoloop; chemoton; autopoiesis minimal model; Rosen $(M,R)$ arithmetic example | Established existence constructions `[P]` | Almost all are designer-supplied initial configurations/rules; "planner-achievable" is easy and is not the phenomenon. |
| **2. Legally reachable** | Autopoiesis spontaneous generation from random arrangement (Varela et al. 1974); RAF structural existence; Kauffman percolation; Eigen quasi-species; $(M,R)$ formal possibility | Simulation/formal existence `[P/R]` | Structural RAF existence ≠ dynamical reachability (needs spontaneous uncatalysed reactions; Hordijk & Steel 2018); autopoiesis result depends on undocumented inhibition; $(M,R)$ central result needs restrictive conditions and lacks biological example. |
| **3. Typical endogenous** | Stochastic autopoiesis model (fixed probability rules); random catalysis models (fixed food/catalysis distribution); deterministic evoloop; GARD simulation | Model-specific probabilities `[P]` | Almost all models use synchronous global update or well-mixed stochastic kinetics; "typical" is relative to a supplied distribution; no schedule-information theory. Vasas: typical compositional dynamics has negligible response to selection. |
| **4. Fair-schedule robust** | Essentially not addressed. | — | Von Neumann automata require an empty disturbance-free environment (McMullin 2004); Langton loops die from collisions/space exhaustion; Sayama's evoloop dynamics depend on deterministic synchronous CA schedule. No study of arbitrary fair schedules or causal-equivalence classes. |
| **5. Self-maintaining** | Autopoiesis; closure of constraints; chemoton; $(M,R)$; RAF; autopoiesis model | Established definitions and model reports `[P]` | Closure alone ≠ function/differentiation (Mossio et al.); flame/hurricane counterexamples; K not produced in 1974 model; ad hoc inhibition; small-cell limit; RAF lacks boundary; Vasas: self-sustaining composomes not evolvable; Rosen: autocatalytic set need not be $(M,R)$-closed. |
| **6. Self-enabling** | Sayama evoloop (hand-enhanced adaptability, selection toward smaller loops); Hordijk & Steel boundary-as-catalyst → higher-level RAF; Rosen organizational invariance; Krakauer NTIC/autonomy; Di Paolo adaptivity | Mostly existence/programmatic `[P/PROG]` | Vasas: no evolvability; Hordijk & Steel: RAF necessary not sufficient; evoloop fixed fitness landscape; adaptivity manually engineered; no demonstrated self-enabling closure without a designer-supplied capacity. |
| **7. Sustained unbounded cumulative development** | Bedau's supple adaptation (reports no ALife model achieves it); Banzhaf et al. open-endedness definitions and finite-system limits; Holloway & Marks impossibility of unbounded novelty detection; Sayama finite-space collapse | Negative/limit results `[P]` | No established example; finite universe/resource arguments; Chaitin bound; finite CA cannot establish theoretical open-endedness; must use unbounded families/capacity measures. |

---

## 9. Implications and counterexamples for the program

### 9.1 Implication register

1. **Self-maintenance is not generativity.** Autopoiesis, closure of constraints, flames/hurricanes, RAFs and GARD composomes show that closure/self-maintenance can exist without differentiation, adaptivity, heredity or cumulative development (Mossio et al. 2009; Di Paolo 2005; Vasas et al. 2010). Levels 5 → 6 → 7 are non-implications without extra conditions. `[P]`
2. **Reproduction is not self-maintenance.** Von Neumann/Burks automata are logically self-reproducing but fragile and require a disturbance-free empty environment; Langton loops reproduce but die from collisions and space exhaustion; Sayama's evoloop needs a dissolving state to sustain turnover. The program must treat repair/maintenance and reproduction as separate axes. `[P/R]`
3. **Structural possibility is not dynamical typicality.** RAFs are graph-theoretic possibilities; closed RAFs are stable states requiring spontaneous reactions to reach; Hordijk & Steel explicitly say RAF existence is "not proof that the chemistry will run or persist dynamically"; Vasas shows a self-sustaining compositional system can be dynamically non-evolvable. `[P]`
4. **Boundary/individuation is a substantive condition.** Autopoiesis requires a self-generated boundary; McMullin's individuation test; RAF needs an added boundary catalyst; Krakauer's boundaries are partition-dependent; Banzhaf's individuality shortcut. Any claim of "an organization" must specify how its boundary is produced, maintained, and distinguished from environment, not merely assumed. `[P]`
5. **The default failure mode is trivial copying or encoded shape.** Langton's modulo-2 example, Burks's infection cell, Doubrovinski's parity rule/infection automaton, McMullin's warning that Zeleny's results may have been implicitly programmed into micro rules, and the hand-designed loops/rules of Langton/Sayama all show that observed reproduction/organization can be an artefact of the rule or initial condition. The program's homogeneous/rootless requirement is not a stylistic preference; it targets the central methodological failure of the field. `[P]`
6. **Observation and intervention are part of the definition, not an afterthought.** Krakauer's partitions/time scales; Doubrovinski's Propositions 12–13 (run-only criteria cannot distinguish copying from construction; rule-relative information is required); Sayama's observer CA; Langton's "responsibility resides in the parent." This supports the program's separator of generator/observer/evaluator roles, and suggests any organization test should include interventions (perturb code vs machine; remove parts; alter boundary) rather than run statistics alone. `[P/PRE]`
7. **Schedules, clocks, and causal equivalence are largely absent from this literature.** CAs assume a global synchronous update; autopoiesis models use discrete synchronous steps; chemical models use ODEs or Gillespie with a global time parameter; Eigen's equations and RAFs are aspatial/well-mixed or lattice-bound. None of these analyses treats schedule order as an experimental variable or distinguishes linearizations from physically distinct causal histories. The program's path-6 schedule dependence has no direct precedent here; the literature therefore cannot be used to justify importing a synchronous schedule as neutral. `[P/R]`
8. **Finite-resource and asymptotic cautions.** Sayama's evoloop collapses to the smallest species in finite space; von Neumann's construction assumes an infinite cellular array; Banzhaf et al. argue finite systems cannot be theoretically open-ended; Holloway & Marks show unbounded novelty cannot be algorithmically certified. Level 7 must be formulated as an unbounded family/capacity with resource scaling, not as a finite-run trend. `[P]`
9. **Definitions are framework-relative and contested.** Autopoiesis, closure of constraints, $(M,R)$, RAF, chemoton, and informational individuality are not equivalent; each highlights a different necessary condition. No single definition is consensual; the program should explicitly choose which distinctions it needs and preserve the counterexamples separating them. `[P/CONTESTED]`
10. **Physicality/implementation is unresolved.** Fleischaker (via McMullin) restricts autopoiesis to the physical domain; Varela (1979) generalises to arbitrary domains; McMullin argues computational realisations are still physical; Di Paolo warns that removing physicality makes trivial CA attractors "alive." The program's stance on what counts as an admissible realization should not silently adopt any one side. `[R/P; CONTESTED]`
11. **What a genuine program advance would look like.** Relative to this literature: (a) a precise non-implication map across levels with minimal side conditions; (b) a schedule/causal-equivalence-sensitive theorem relating scheduler information to accessible organization; (c) a homogeneous, decay-and-repair-closed mechanism that does not encode the target or supply a seed; (d) an endogenous-time notion of geometry and a comparison with low-diameter networks; (e) a capacity measure for cumulative development that avoids monotone-under-inclusion scalars and finite-run overclaiming. `[Assessment]`

### 9.2 Counterexample register

| Counterexample / boundary | What it refutes or constrains | Source |
|---|---|---|
| Infection cell (2-state rule spreads "one") | Single-cell "reproduction" is not self-reproduction; count-based criteria are insufficient | Burks 1969 `[P]` |
| Modulo-2 CA single "on" → five cells | Passive reproduction by transition rules is not self-reproduction | Langton 1984 `[P]` |
| Parity rule copies every pattern | Proliferation/counts cannot define self-reproduction; agency condition (S4) needed | Doubrovinski 2026 `[PRE]` |
| Two generational systems with identical runs, one built, one copied | Run-only criteria cannot distinguish construction from copying; interventions required | Doubrovinski 2026 `[PRE]` |
| Rule-supplied machine ($R_w$) | Criteria ignoring the rule attribute rule information to the object | Doubrovinski 2026 `[PRE]` |
| Flame/hurricane/water cycle | Closure/self-maintenance does not imply function or organizational differentiation | Mossio et al. 2009; Montévil & Mossio 2015 `[P]` |
| Single-catalyst autocatalytic set | Material complexity/autocatalysis does not imply functional differentiation | Mossio et al. 2009 `[P]` |
| Varela et al. 1974 catalyst $K$ not produced | Alleged production closure is not complete; supplied catalyst | McMullin 2004 `[P/R]` |
| Chain-based bond inhibition not in 1974 algorithm | Published description under-determines the reported phenomenon; reproducibility problem | McMullin & Varela 1997; McMullin 2004 `[P]` |
| GARD compositional assemblies | Self-sustaining compositional inheritance can be too inaccurate for selection/evolvability | Vasas et al. 2010 `[P]` |
| Autocatalytic set failing $(M,R)$ organizational invariance | Autocatalytic closure ≠ Rosen closure to efficient causation | Letelier et al. 2006 `[P]` |
| No experimental hypercycle/chemoton | Model existence ≠ chemical realization | Hordijk & Steel 2018; Griesemer 2015 `[R]` |
| Sayama evoloop fixed fitness landscape | Selection + variation can occur without open-ended cumulative development | Sayama 1999 `[P]` |
| Finite-space loop colony collapse | Finite resources + no dissolution → passive death; no unbounded growth | Langton 1984; Sayama 1998 `[P]` |
| Chaitin bound on novelty detection | No algorithmic detector/consistent axiomatic system can certify unbounded novelty | Holloway & Marks 2018 `[P]` |
| Finite system exponentially exhausts level-0 entities | Finite discrete systems cannot be theoretically open-ended (conjecture/argument) | Banzhaf et al. 2016 `[P]` |
| Autonomy monotone under system enlargement | "Maximise autonomy" cannot alone define a boundary; rewards larger systems | Krakauer et al. 2014 `[P]` |
| Assembly index = compression; no unique advantage | A computable complexity index need not identify selection/construction | Uthamacumaran et al. 2024 `[P/CONTESTED]` |

---

## 10. Gaps and next reading

**Gaps identified by this pass.**

- **Schedule/endogenous time.** No source in this set treats event order, fairness, or causal-equivalence classes of independent events as a variable; all use synchronous CA updates or global-time kinetics. Need to compare with distributed-computing scheduling, asynchronous cellular automata, Petri nets, and trace theory.
- **Rootless homogeneous generation.** The constructive models either supply an initial loop/seed/description (Langton, Sayama, von Neumann) or a catalyst/membrane/food set (Varela, Gánti, RAF); none demonstrates a fully symmetric rootless spontaneous generation of a *differentiated, generative* organization.
- **Repair closure without a designer.** Autopoiesis is the closest (self-repair via boundary turnover), but its 1974 implementation needs an undocumented local inhibition and is limited to small cells; Sayama's dissolution is not repair. A general theory of repair closure under local disturbances is missing.
- **Unbounded cumulative development.** Bedau's negative assessment, Vasas's negative evolvability result, Banzhaf's finite-system argument, and Holloway–Marks's unprovability result all point to the need for carefully defined unbounded families and asymptotic capacity measures.
- **Physicality/implementation.** The Fleischaker–McMullin–Di Paolo dispute remains unresolved; Varela's generalized operational closure raises the "trivial autonomy" worry.
- **Non-geometric comparison.** The reviewed literature is dominated by 2D lattices and well-mixed chemistry; no comparison with low-diameter/non-geometric networks, as the program requires.

**Suggested next reading (not yet read in this pass; labels provisional).**

- Bourgine & Stewart (2004), *Autopoiesis and cognition*, Artificial Life 10(3):327–346 — formal/computational elaboration of autopoiesis.
- Ono & Ikegami (2000), *Self-maintenance and self-reproduction in an abstract cell model*, J. Theor. Biol. 206:243–253 — abstract cell model with self-maintenance and reproduction.
- Fleischaker (1988), *Autopoiesis: The status of its system logic*, BioSystems 22:37–49; and the 1992 *Journal of General Systems* autopoiesis debate — physicality and definition debates.
- Ruiz-Mirazo & Moreno (2004), *Basic autonomy as a fundamental step in the synthesis of life*, Artificial Life 10(3):235–260 — thermodynamic/basic autonomy.
- Dittrich & Speroni di Fenizio (2007), *Chemical organization theory*, Bull. Math. Biol. 69:1199–1231 — formal organizations and self-maintenance.
- Hordijk, Steel & Dittrich (2018), *Autocatalytic sets and chemical organizations*, New J. Phys. 20:015011 — formal correspondence.
- Adams, Zenil, Davies & Walker (2017), *Formal definitions of unbounded evolution and innovation reveal universal mechanisms for open-ended evolution in dynamical systems*, Scientific Reports 7:997 — formal unbounded evolution definitions.
- Bedau et al. (2000), *Open problems in artificial life*, Artificial Life 6(4):363–376.
- McMullin (1997) SFI Working Paper 97-01-001 — full algorithm/reimplementation details and FORTRAN source.

---

## 11. Bibliography

Bibliographic details are given in full; URLs/DOIs were checked where available. Evidence labels refer to how the source was used in this note.

1. **Varela, F. G., Maturana, H. R., & Uribe, R. (1974).** Autopoiesis: The organization of living systems, its characterization and a model. *BioSystems*, 5(4), 187–196. DOI: 10.1016/0303-2647(74)90031-8. `[P]` (PDF via University of Sussex mirror: https://users.sussex.ac.uk/~inmanh/adsys10/Readings/Varela_etal_-_1974_-_Autopoiesis_the_organization_of_the_living_characterization_n_model_-_Biosystems.pdf)
2. **Maturana, H. R. (1975).** The organization of the living: A theory of the living organization. *International Journal of Man-Machine Studies*, 7(3), 313–332. DOI: 10.1016/S0020-7373(75)80015-0. `[P]`
3. **Maturana, H. R., & Varela, F. J. (1980).** *Autopoiesis and Cognition: The Realization of the Living*. Dordrecht: D. Reidel. DOI: 10.1007/978-94-009-8947-4. `[P-abs/R]`
4. **Varela, F. J. (1979).** *Principles of Biological Autonomy*. New York: Elsevier/North-Holland. `[R via Di Paolo 2005]`
5. **McMullin, B., & Varela, F. J. (1997).** Rediscovering computational autopoiesis. In P. Husbands & I. Harvey (eds.), *Proceedings of the Fourth European Conference on Artificial Life (ECAL97)*. MIT Press. Also: McMullin, B. (1997), *Computational Autopoiesis: The Original Algorithm*, SFI Working Paper 97-01-001. URL: https://www.eeng.dcu.ie/~alife/bmcm-ecal97/bmcm-ecal97.html ; SFI PDF: https://sfi-edu.s3.amazonaws.com/sfi-edu/production/uploads/sfi-com/dev/uploads/filer/97/0b/970bf652-6704-44de-8f42-e2f4d655917a/97-01-001.pdf. `[P for SFI report; P-abs for ECAL paper]`
6. **McMullin, B. (2004).** Thirty years of computational autopoiesis: A review. *Artificial Life*, 10(3), 277–295. DOI: 10.1162/1064546041255548. `[P]` (via Wayback Machine mirror)
7. **Di Paolo, E. A. (2005).** Autopoiesis, adaptivity, teleology, agency. *Phenomenology and the Cognitive Sciences*, 4(4), 429–452. DOI: 10.1007/s11097-005-9002-y. `[P]`
8. **Mossio, M., Saborido, C., & Moreno, A. (2009).** An organizational account of biological functions. *British Journal for the Philosophy of Science*, 60(4), 813–841. DOI: 10.1093/bjps/axp036. `[P]`
9. **Montévil, M., & Mossio, M. (2015).** Biological organisation as closure of constraints. *Journal of Theoretical Biology*, 372, 179–191. DOI: 10.1016/j.jtbi.2015.02.029. `[P]`
10. **Mossio, M., & Moreno, A. (2010).** Organisational closure in biological organisms. *History and Philosophy of the Life Sciences*, 32(2–3), 269–288. PMID: 21162371. `[P-abs]`
11. **Rosen, R. (1958).** A relational theory of biological systems. *Bulletin of Mathematical Biophysics*, 20(3), 245–260. DOI: 10.1007/BF02478302. `[R via Letelier et al. 2006]`
12. **Rosen, R. (1991).** *Life Itself: A Comprehensive Inquiry into the Nature, Origin, and Fabrication of Life*. New York: Columbia University Press. `[R]`
13. **Letelier, J.-C., Soto-Andrade, J., Guíñez Abarzúa, F., Cornish-Bowden, A., & Cárdenas, M. L. (2006).** Organizational invariance and metabolic closure: Analysis in terms of (M,R) systems. *Journal of Theoretical Biology*, 238(4), 949–961. DOI: 10.1016/j.jtbi.2005.07.007. `[P]`
14. **Letelier, J.-C., Cárdenas, M. L., & Cornish-Bowden, A. (2011).** From L'Homme Machine to metabolic closure: Steps towards understanding life. *Journal of Theoretical Biology*, 286, 100–113. DOI: 10.1016/j.jtbi.2011.06.033. `[R]`
15. **Cárdenas, M. L., Letelier, J.-C., Gutierrez, C., Cornish-Bowden, A., & Soto-Andrade, J. (2010).** Closure to efficient causation, computability and artificial life. *Journal of Theoretical Biology*, 263(1), 79–92. DOI: 10.1016/j.jtbi.2009.11.010. `[R/CONTESTED]`
16. **von Neumann, J. (1966).** *Theory of Self-Reproducing Automata* (A. W. Burks, ed.). Urbana: University of Illinois Press. `[P via Burks 1969]`
17. **Burks, A. W. (1969).** *Von Neumann's Self-Reproducing Automata*. Technical Report 08226-11-T, University of Michigan. URL: https://fab.cba.mit.edu/classes/MAS.865/topics/self_replication/Burks.pdf. `[P]`
18. **Codd, E. F. (1968).** *Cellular Automata*. New York: Academic Press. `[R via Langton 1984]`
19. **Langton, C. G. (1984).** Self-reproduction in cellular automata. *Physica D: Nonlinear Phenomena*, 10(1–2), 135–144. DOI: 10.1016/0167-2789(84)90256-2. `[P]`
20. **Langton, C. G. (1989).** Artificial Life. In C. G. Langton (ed.), *Artificial Life: Proceedings of an Interdisciplinary Workshop on the Synthesis and Simulation of Living Systems* (pp. 1–47). Redwood City, CA: Addison-Wesley. `[P-partial via Langton's later "A New Definition of Artificial Life", https://www.fisica.unam.mx/personales/mir/langton.pdf]`
21. **Sayama, H. (1998).** Introduction of structural dissolution into Langton's self-reproducing loop. In C. Adami et al. (eds.), *Artificial Life VI*. MIT Press. URL: https://cseweb.ucsd.edu/~rik/alife6/papers/IN79.html. `[P-abs]`
22. **Sayama, H. (1999).** A new structurally dissolvable self-reproducing loop evolving in a simple cellular automata space. *Artificial Life*, 5(4), 343–365. DOI: 10.1162/106454699568818. `[P]`
23. **Bedau, M. A. (1998).** Four puzzles about life. *Artificial Life*, 4(2), 125–140. DOI: 10.1162/106454698568486. `[P]`
24. **Banzhaf, W., Baumgaertner, B., Beslon, G., Doursat, R., Foster, J. A., McMullin, B., de Melo, V., Miconi, T., Spector, L., Stepney, S., & White, A. W. T. (2016).** Defining and simulating open-ended novelty: requirements, guidelines, and challenges. *Theory in Biosciences*, 135(3), 131–161. DOI: 10.1007/s12064-016-0229-7. `[P]`
25. **Holloway, E., & Marks, R. (2018).** Observation of unbounded novelty in evolutionary algorithms is unknowable. In L. Rutkowski et al. (eds.), *Artificial Intelligence and Soft Computing (ICAISC 2018)*, LNAI 10841, pp. 395–404. Springer. DOI: 10.1007/978-3-319-91253-0_37. `[P]`
26. **Kauffman, S. A. (1986).** Autocatalytic sets of proteins. *Journal of Theoretical Biology*, 119(1), 1–24. DOI: 10.1016/S0022-5193(86)80047-9. `[P-abs/metadata; claims via OLEB presentation and later reviews]`
27. **Kauffman, S. A., Farmer, J. D., & Packard, N. H. (1986).** Autocatalytic sets of proteins. *Origins of Life and Evolution of the Biosphere*, 16(3–4), 446–447. DOI: 10.1007/BF02422126. `[P]`
28. **Farmer, J. D., Kauffman, S. A., & Packard, N. H. (1986).** Autocatalytic replication of polymers. *Physica D: Nonlinear Phenomena*, 22(1–3), 50–67. DOI: 10.1016/0167-2789(86)90233-2. `[R/P-abs]`
29. **Eigen, M., & Schuster, P. (1977).** The hypercycle: A principle of natural self-organization. Part A: Emergence of the hypercycle. *Naturwissenschaften*, 64, 541–565. DOI: 10.1007/BF00450633. `[P]`
30. **Gánti, T. (1975).** Organization of chemical reactions into dividing and metabolizing units: The chemotons. *BioSystems*, 7, 15–21. DOI: 10.1016/0303-2647(75)90038-6. `[R via Griesemer 2015; Hordijk & Steel 2018]`
31. **Gánti, T. (2003).** *The Principles of Life* (with commentary by J. Griesemer and E. Szathmáry). Oxford: Oxford University Press. `[R via Griesemer 2015]`
32. **Gánti, T. (2003).** *Chemoton Theory, Vol. 1: Theoretical Foundations of Fluid Machineries; Vol. 2: Theory of Living Systems*. New York: Kluwer Academic/Plenum. `[R via Griesemer 2015]`
33. **Griesemer, J. (2015).** The enduring value of Gánti's chemoton model and life criteria: Heuristic pursuit of exact theoretical biology. *Journal of Theoretical Biology*, 381, 23–28. DOI: 10.1016/j.jtbi.2015.05.016. `[P]`
34. **Hordijk, W., & Steel, M. (2004).** Detecting autocatalytic, self-sustaining sets in chemical reaction systems. *Journal of Theoretical Biology*, 227(4), 451–461. DOI: 10.1016/j.jtbi.2003.11.020. `[R; metadata verified]`
35. **Hordijk, W., & Steel, M. (2015).** Autocatalytic sets and boundaries. *Journal of Systems Chemistry*, 6, 1. DOI: 10.1186/s13322-014-0006-2. `[P]`
36. **Hordijk, W., & Steel, M. (2018).** Autocatalytic networks at the basis of life's origin and organization. *Life*, 8(4), 62. DOI: 10.3390/life8040062. `[P]`
37. **Steel, M., & Hordijk, W. (2018).** Tractable models of self-sustaining autocatalytic networks. arXiv:1801.03953 [q-bio.MN]. `[P]`
38. **Hordijk, W. (2019).** A history of autocatalytic sets. *Biological Theory*, 14(4), 224–246. DOI: 10.1007/s13752-019-00330-w. `[P]`
39. **Vasas, V., Szathmáry, E., & Santos, M. (2010).** Lack of evolvability in self-sustaining autocatalytic networks constrains metabolism-first scenarios for the origin of life. *PNAS*, 107(4), 1470–1475. DOI: 10.1073/pnas.0912628107. `[P]`
40. **Dittrich, P., & Speroni di Fenizio, P. (2007).** Chemical organization theory. *Bulletin of Mathematical Biology*, 69(4), 1199–1231. `[R via Hordijk 2018/2019]`
41. **Krakauer, D. C., Bertschinger, N., Olbrich, E., Ay, N., & Flack, J. C. (2014).** The information theory of individuality. arXiv:1412.2447 [q-bio.PE]. Published (2020) *Theory in Biosciences*, 139(2), 209–223. DOI: 10.1007/s12064-020-00313-7. `[P]`
42. **Walker, S. I., & Davies, P. C. W. (2013).** The algorithmic origins of life. *Journal of the Royal Society Interface*, 10(79), 20120869. DOI: 10.1098/rsif.2012.0869. `[P/PROG]`
43. **Doubrovinski, K. (2026).** Copying versus self-construction in cellular automata: an algorithmic-information approach to self-reproduction. arXiv:2611.31293 [cs.FL]. `[PRE]`
44. **Sharma, A., Czégel, D., Lachmann, M., Kempes, C. P., Walker, S. I., & Cronin, L. (2023).** Assembly theory explains and quantifies selection and evolution. *Nature*, 622(7982), 321–328. DOI: 10.1038/s41586-023-06600-9. `[P-partial; CONTESTED]`
45. **Uthamacumaran, A., Abrahão, F. S., Kiani, N. A., & Zenil, H. (2024).** On the salient limitations of the methods of assembly theory and their classification of molecular biosignatures. *npj Systems Biology and Applications*, 10(1), 82. DOI: 10.1038/s41540-024-00403-y. `[P/CONTESTED]`
46. **Jaeger, J. (2024).** Assembly theory: What it does and what it does not do. *Journal of Molecular Evolution*, 92(2), 87–92. DOI: 10.1007/s00239-024-10163-2. `[P-abs]`
47. **Lynch, M. (2025).** Complexity myths and the misappropriation of evolutionary theory. *PNAS*, 122(23), e2425772122. DOI: 10.1073/pnas.2425772122. `[P-abs/snippet]`
48. **Bourgine, P., & Stewart, J. (2004).** Autopoiesis and cognition. *Artificial Life*, 10(3), 327–346. `[R via Di Paolo 2005; not read in this pass]`
49. **Ono, N., & Ikegami, T. (2000).** Self-maintenance and self-reproduction in an abstract cell model. *Journal of Theoretical Biology*, 206(2), 243–253. `[R via Di Paolo 2005; not read in this pass]`
50. **Fleischaker, G. R. (1988).** Autopoiesis: The status of its system logic. *BioSystems*, 22(1), 37–49. `[R via McMullin 2004; not read in this pass]`
51. **Ruiz-Mirazo, K., & Moreno, A. (2004).** Basic autonomy as a fundamental step in the synthesis of life. *Artificial Life*, 10(3), 235–260. `[R via Di Paolo 2005; not read in this pass]`
52. **Hordijk, W., Steel, M., & Dittrich, P. (2018).** Autocatalytic sets and chemical organizations: Modeling self-sustaining reaction networks at the origin of life. *New Journal of Physics*, 20, 015011. DOI: 10.1088/1367-2630/aa9fcd. `[R via Hordijk 2019]`
53. **Sousa, F. L., Hordijk, W., Steel, M., & Martin, W. F. (2015).** Autocatalytic sets in *E. coli* metabolism. *Journal of Systems Chemistry*, 6, 4. `[R via Hordijk & Steel 2018/Hordijk 2019]`
54. **Vaidya, N., Manapat, M. L., Chen, I. A., Xulvi-Brunet, R., Hayden, E. J., & Lehman, N. (2012).** Spontaneous network formation among cooperative RNA replicators. *Nature*, 491, 72–77. `[R via Hordijk & Steel 2018]`
55. **Ashkenasy, G., Jegasia, R., Yadav, M., & Ghadiri, M. R. (2004).** Design of a directed molecular network. *PNAS*, 101(30), 10872–10877. `[R via Hordijk & Steel 2018]`
56. **Adams, A., Zenil, H., Davies, P. C. W., & Walker, S. I. (2017).** Formal definitions of unbounded evolution and innovation reveal universal mechanisms for open-ended evolution in dynamical systems. *Scientific Reports*, 7, 997. `[R via Uthamacumaran et al. 2024; not read in this pass]`
57. **Bedau, M. A., McCaskill, J. S., Packard, N. H., Rasmussen, S., Adami, C., Green, D. G., Ikegami, T., Kaneko, K., & Ray, T. S. (2000).** Open problems in artificial life. *Artificial Life*, 6(4), 363–376. `[R; not read in this pass]`
58. **Letelier, J. C., Marín, G., & Mpodozis, J. (2003).** Autopoietic and (M,R) systems. *Journal of Theoretical Biology*, 222(2), 261–272. DOI: 10.1016/S0022-5193(03)00034-1. `[R via McMullin 2004]`
59. **Gánti, T. (1971).** *Az élet principuma* [The principle of life]. Budapest: Gondolat. (In Hungarian.) `[R via Griesemer 2015]`

---

*End of note. This file is the only repository output of this task. No repository files outside `notes/spontaneous_organization/literature/01_artificial_life_autopoiesis.md` were created or modified.*
