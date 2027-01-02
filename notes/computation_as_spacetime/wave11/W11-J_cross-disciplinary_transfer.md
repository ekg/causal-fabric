# W11-J — Cross-disciplinary constructive mechanisms and transfer

**Program:** *Computation as Spacetime*, Wave 11, lane W11-J.
**Status:** literature/transfer lane; structured source ledger plus concrete transfer hypotheses and test designs. No novelty or priority claim is made for any source result. No biological, evolutionary, agency, metric, curvature, dimension, Lorentzian, quantum-gravity, or physical claim is made. No completion of the overall program is claimed.

**Evidence labels (this note).**

| Label | Meaning |
|---|---|
| `[P]` | Primary full text (PDF/HTML/OCR) fetched and the named definition/theorem/section was inspected this pass. |
| `[P-a]` | Primary abstract/introduction only read this pass; no theorem/pagination claim beyond the abstract. |
| `[S]` | Secondary or search-level only (explicitly named); not a primary read this pass. |
| `[I]` | Inherited internal result read this pass from the program notes, carrying its own prior verification label. |
| `[H]` | Transfer hypothesis, design, or distinction derived here; not an established theorem. |
| `[E]` | Exact finite computation in `experiments/computation_as_spacetime/wave11/W11_J_cross_disciplinary/` (results recorded and rerun this pass). |
| `[O]` | Open/unresolved. |

**Read this pass.** `DIRECTION.md` (full); `notes/computation_as_spacetime/wave11/WAVE11_BRIEF.md`; `notes/computation_as_spacetime/wave10/SYNTHESIS_WAVE10.md` (opening sections and result ledger); `notes/computation_as_spacetime/wave7/W7-K_cross_disciplinary_transfer.md`; `notes/computation_as_spacetime/wave3/CROSS_DISCIPLINARY_TRANSFER.md`; `notes/computation_as_spacetime/wave4/T9_verified_primary_sources.md`; `notes/computation_as_spacetime/wave6/W6-H_source_page_maps.md`; `notes/computation_as_spacetime/wave11/ORCHESTRATION_LOG.md`. Not all prior wave notes were re-read. External primary sources are in §2. Only the files in §8 were created; no prior file was modified; no commit.

---

## 0. Orientation record (per `AGENTS.md`, citing `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** What must a local causal fabric possess for *sustained generative* organization — distinctions maintained through interventions, transformations continuing, new structure arising and interacting without annihilation — and which mechanisms from neighboring fields are exact operational templates, which require supplied extra structure, and which fail as transfers? This lane surveys constructive mechanisms (not merely no-go boundaries) from autocatalytic/chemical reaction networks, cells/morphogenesis/autopoiesis, distributed self-stabilizing systems, assembly theory, cellular automata/gliders, and causal-set/network models.
2. **Alternatives and assumptions held open.** The program's local consumptive reaction/assembly/rewrite worlds; algebraic chemistry organizations; RAF/CRN closure; autopoietic production networks; asynchronous/self-stabilizing state machines and population protocols; assembly spaces with copy number; cellular-automaton particles and universal rules; causal sets and dynamical graph models. For each source, the **realization class**, **supplied data** (food set, stoichiometry, distinguished anchor, interaction graph/fairness, diffusion geometry, building blocks, synchronous update, causal order/sprinkling), **observation/intervention semantics**, and **damage/fault model** are named. No primitive global clock, foliation, metric, dimension, lattice, topology, observer frame, physical substrate, or selection mechanism is installed; graph topology is a supplied carrier, not derived spacetime.
3. **What counts as conceptual advance, boundary, or failure.** Advance for this lane: a transferable *constructive mechanism schema* with exact hypotheses and a concrete local-fabric test design that could produce maintenance, repair, or cumulative structure, or an exact boundary showing a proposed mechanism fails when a hypothesis is changed. Boundary: an exact source theorem/counterexample naming the required supplied data or the dropped hypothesis. Failure: treating a biological definition or a cost-model-specific theorem as an intrinsic causal-fabric theorem; relabeling a supplied template as emergent; a single scalar (assembly index, population count, flux) presented as generativity; treating periodic motion or universal computation alone as sustained organization.
4. **How proxy progress is avoided.** The number of sources, theorems, domains, or finite checks is audit evidence only. The load-bearing content is the explicit ledger of *what is supplied, what is derived, what is exact, and what fails under changed assumptions*, plus the transfer hypotheses and test designs in §4–§5.
5. **Unresolved and possible redirection.** No source supplies a fabric-intrinsic, resources-indexed predicate for open-ended generativity or a derivation of geometry from sustained organization. The strongest transferable schemata are: (i) operational closure/self-maintenance as a *supplied-scheme* fixed-point/flux condition; (ii) clock-free convergence with explicit fairness and symmetry breaking; (iii) local reaction-diffusion instability under supplied geometry and noise; (iv) assembly-like construction depth + multiplicity as a relative profile, not a scalar; (v) periodic particles/universality as controls showing persistence-computation without repair; (vi) causal-order distance estimators requiring continuum/sprinkling supplements. Findings redirect W11 toward testing multi-dimensional profiles and failure-of-repair controls rather than importing biological or physical conclusions.

---

## 1. Method and transfer discipline

A **transfer** below is one of:

- **T (template)**: the source's definitions can be restated for a declared local causal-fabric realization class without changing the hypotheses.
- **C (conditional)**: the source theorem applies only after adding supplied data or restrictions (e.g., complete interaction graph, distinguished anchor, synchronous update, manifold/diffusion geometry, food set/stoichiometry).
- **B (boundary/refusal)**: the source supplies an exact theorem or counterexample showing a proposed transfer fails or a hypothesis cannot be dropped.
- **A (analogy only)**: structural resemblance; no theorem or embedding established.

Every entry in §2 records bibliography, URL, read status, exact locator(s), and the operational content. Transfer hypotheses in §4 are `[H]` designs, not source theorems.

---

## 2. Structured source ledger

### 2.1 Autocatalytic and chemical reaction networks

#### S1. Steel & Hordijk, *Tractable models of self-sustaining autocatalytic networks* — `[P]`

- **Citation/version read:** M. Steel, W. Hordijk, "Tractable models of self-sustaining autocatalytic networks", arXiv:1801.03953v2 (2018), https://arxiv.org/html/1801.03953v2 (HTML full text read).
- **Verified locators:** §1.1 (CRS `Q=(X,ℛ,C,F)`, RAF definition, food-generated closure, reflexively autocatalytic); §1.1 combinatorial results (maxRAF existence/uniqueness and polynomial-time construction); §3 Definitions of `Q|Y`, genRAF, generating sequence; **Lemma 1** (genRAF and each set in its generating sequence is a closed RAF; sequence nested); **Theorem 2(i)–(iv)**; Figure 6(a)/(b); binary-polymer maxRAF example.
- **Exact content read:**
  - If `Q` has a RAF then it has a **unique maximal RAF** containing all other RAFs (`maxRAF(Q)`); deciding existence and constructing `maxRAF` is polynomial-time in `|Q|`. By contrast, finding a smallest/irreducible RAF is noted as hard (search-level `[S]`: "Minimal autocatalytic networks", Steel site PDF returned HTTP 503 this pass; not primary-read).
  - **genRAF definition:** a RAF `ℛ'` for `Q` is generative if there is a sequence `ℛ_1,…,ℛ_k=ℛ'` with (i) `ℛ_1` the closure in `Q` of a RAF of `Q|F`; (ii) for `i>1`, `ℛ_i` the closure in `Q` of a RAF of `Q|Y_i` with `Y_i=F∪π(ℛ_{i-1})`, where `π` is all products. `Q|Y` deletes reactions with a reactant outside `Y` and expands food to `Y`.
  - **Theorem 2:** (i) `Q` contains a genRAF iff the first-stage `ℛ_1` from `Q|F` is nonempty, in which case the iterative maximal construction `ℛ̄(Q)` is a genRAF containing all other genRAFs; (ii) a closed RAF `ℛ'` is a genRAF iff `ℛ'=ℛ̄(Q')` for `Q'=(X,ℛ',C,F)`; (iii) construction/determination is polynomial-time; (iv) deciding whether a given closed genRAF contains a strict closed RAF subset is polynomial-time.
  - **Exact separation examples:** Fig. 6(b) is a RAF that is not a genRAF (cf. genRAF Fig. 6(a)); a binary-polymer `maxRAF` of five reactions has only two closed subRAFs, the full five (not generative) and `{r3,r4,r5}` (a genRAF).
- **Supplied data:** molecule type set `X`, reaction/catalysis scheme `C`, food set `F`, reaction rates only in §4 (not needed here).
- **What it does not provide:** dynamics/damage/repair, spatial carrier, observation map, open-ended type generation, or a theorem that RAF existence implies persistence. `[B]` Static closure ≠ generativity: the maxRAF can be non-generative while a smaller closed RAF is generative.

#### S2. Dittrich & Speroni di Fenizio, *Chemical organization theory* — `[P]`

- **Citation/version read:** P. Dittrich, P. Speroni di Fenizio, "Chemical organization theory: towards a theory of constructive dynamical systems", arXiv:q-bio/0501016v1 (submitted 12 January 2005; journal version *Bull. Math. Biol.* 69(4) (2007) 1199–1231, DOI 10.1007/s11538-006-9130-8); PDF read at https://users.fmi.uni-jena.de/~dittrich/p/DS2005.pdf is a 7-page copy headed 22 June 2005. (Post-audit correction: the 22 June 2005 date is the local PDF copy's header, not the arXiv submission date.)
- **Verified locators:** Definitions 1–13, Lemma 1, Lemma 2, Lemma 3, Theorem 1, Example 1, Example 2 (preprint internal pp. 1–6; page numbers below are PDF pages).
- **Exact content read:**
  - **Def. 1** algebraic chemistry `⟨M,R⟩` with `R: P_M(M)×P_M(M)`, reactions `A→B` on multisets; inflow/outflow via `∅→a` / `a→∅`.
  - **Def. 2** closed set: if `A∈P_M(C)` and `(A→B)∈R` then `B∈P_M(C)`. **Def. 3** closure `G_CL(S)` minimal closed superset; closed sets form a lattice.
  - **Def. 4** semi self-maintaining: every molecule used up in `C` is produced in `C`. **Def. 5** semi-organization = closed + semi self-maintaining.
  - **Def. 6** self-maintaining: exists flux vector `v∈R^n` with `v(A→B)>0` for all reactions with reactants in `C`, `v(A→B)=0` for reactions with a reactant outside `C`, and `Mv≥0` on `C` for the stoichiometric matrix `M`. **Lemma 1:** every organization is a semi-organization.
  - **Def. 7** organization = closed + self-maintaining.
  - **Lemma 2:** in a *catalytic flow system* (all molecules used up only by first-order dilution, otherwise only catalysts), every semi-organization is an organization. **Lemma 3:** in a *consistent reaction system*, the organizations form a lattice `⟨O,⊔,⊓⟩` with uniquely generated `G(C)=G_SM(G_CL(C))`. The text explicitly says that for a **general reaction system** neither organizations nor semi-organizations necessarily form a lattice and unique generation can fail.
  - **Theorem 1 (p. 5):** for dynamics `ẋ=Mv(x)` with `v_j(x)>0` iff reactants of reaction `j` are present (and `v_j=0` otherwise), and abstraction `φ(x)={i:x_i>Θ}` with threshold `Θ` smaller than any positive fixed-point coordinate, **every fixed point `x'` is an instance of an organization**: `φ(x')` is closed and self-maintaining. Proof separates `M=M^++M^-` and uses `Mv(x')=0`.
  - Immediately after Theorem 1: "even if each fixed point is an instance of an organization, an organization does not necessarily possess a fixed point." Attractors: there exists an organization of which all attractor points are instances of a generator; by contrast, for a *general* reaction system unique organization generation may fail.
  - **Exact examples:** Example 1 (4 species, 8 reactions, `9` closed sets, `8` semi self-maintaining, `7` self-maintaining, `6` organizations); Example 2 (`M={a,b}`, reactions `a→2a, b→2b, a+b→a, a→∅, b→∅`; all four subsets are organizations; ODE `ẋ_1=x_1−x_1^2`, `ẋ_2=x_2−x_2^2−x_1x_2`; organizations `{a,b}` has no fixed point — see lab `[E]`).
- **Supplied data:** molecule set, reaction stoichiometry, threshold `Θ`, flux/presence semantics, dynamics `v(x)` for Theorem 1.
- **What it does not provide:** damage/repair, spatial locality, observation map, generativity of new types, or a converse theorem. `[B]` Fixed point ⇒ organization, not conversely; lattice structure is conditional on consistent reaction systems.

#### S3. Minimal RAF hardness — `[S]` (search-level only)

- Search result cited "Minimal autocatalytic networks" (Steel site `min-RAF_published.pdf`, HTTP 503 on fetch this pass): finding a smallest RAF is NP-hard, in contrast to polynomial maxRAF. `[S]` Not primary-read; do not cite a theorem number or use quantitatively. This is a complexity boundary only, not a transfer theorem.

### 2.2 Biological cells, morphogenesis, autopoiesis

#### S4. Varela, Maturana & Uribe, *Autopoiesis: the organization of living systems, its characterization and a model* — `[P]`

- **Citation:** F. J. Varela, H. R. Maturana, R. Uribe, *BioSystems* **5**(4) (May 1974) 187–196, DOI 10.1016/0303-2647(74)90031-8. PDF read (OCR text; 10 pp.) at https://users.sussex.ac.uk/~inmanh/adsys10/Readings/Varela_etal_-_1974_-_Autopoiesis_the_organization_of_the_living_characterization_n_model_-_Biosystems.pdf.
- **Verified locators:** §1 (introduction, PDF p. 1); §§3–5 (autopoietic organization, autonomy/allopoiesis, living organization, PDF pp. 2–3); §6 "A Minimal Case: The Model" (PDF pp. 3–5); §7 "Tessellation and Molecules" (PDF pp. 5–6); §8 summary points A–D (PDF p. 6); §9 six-point key (PDF pp. 6–7).
- **Exact content read:**
  - Organization is the network of interactions/components constituting a unity; "the same organization may be realized in different systems with different kinds of components as long as these components have the properties which realize the required relations" (§2, PDF p. 2).
  - Autopoietic system: a network of production processes that produces its own components and boundary and maintains its organization invariant; a domain in which it compensates perturbations; if the production network is disrupted the unity disintegrates (§4, PDF p. 2).
  - Reproduction is explicitly **not** a constitutive feature of living organization (§5, PDF p. 3); reproduction/evolution are secondary to establishing the unity.
  - The minimal model: a two-dimensional quadratic grid with substrate `0`, catalyst `*`, links `0` produced by interaction `[1]`, bonding `[2]`, spontaneous decay `[3]`; an enclosure of links keeps `*` inside, interior production replaces decaying boundary links, so the enclosure stays closed under continuous turnover (§6, PDF pp. 3–5).
  - Exact quote-level caveats: "This unity cannot be described in geometric terms because it is not defined by the spatial relations of its components" (PDF p. 5); "the autopoietic organization is neither represented nor embodied in Schema 1, as in general no organization is represented or embodied in the properties that realize it" (PDF p. 5); "the necessary feature is the presence of a boundary which is produced by a dynamics such that the boundary creates the conditions required for this dynamics" (PDF p. 5–6). Components require specificity of interactions, forms of linkage, mobility, and decay; "none of these properties are dispensable" (§7, PDF p. 5–6).
  - `[B]` This is a **definitional/characterization schema and a simulation model**, not an existence/necessity theorem for arbitrary local causal fabrics. It requires supplied component properties, spatial grid/motion, and decay; it says nothing about abiogenesis, evolution, or a fabric-intrinsic generativity predicate.

#### S5. Turing, *The chemical basis of morphogenesis* — `[P]`

- **Citation/version read:** A. M. Turing, *Phil. Trans. R. Soc. Lond. B* **237**(641) (1952) 37–72, DOI 10.1098/rstb.1952.0012; read reprint in *Bull. Math. Biol.* **52**(1/2) (1990) 153–197 via https://molpit.org/files/1421_Turing1952reprint1990.pdf (text extraction; 45 pp.).
- **Verified locators:** abstract (reprint p. 153); §1 model of embryo/morphogens (pp. 153–155); §2 linear-stability background (pp. 155–156); §3 chemical reactions/diffusion (pp. 156–158); §4 breakdown of symmetry/homogeneity (pp. 158–161, including the two-cell example).
- **Exact content read:**
  - Abstract: morphogens react and diffuse through tissue; a homogeneous equilibrium can develop a pattern "due to an instability of the homogeneous equilibrium, which is triggered off by random disturbances"; investigation chiefly concerned with onset of instability; "six essentially different forms"; stationary waves in the most interesting case; applications to Hydra tentacles, whorled leaves, gastrulation, dappling, phyllotaxis.
  - §4: a spherically symmetric state remains spherically symmetric forever; actual irregularity/statistical fluctuations seed the instability. Two-cell example with morphogens `X,Y`, production rates `5X−6Y+1` and `6X−7Y+1`, diffusion rates `0.5` (X) and `4.5` (Y): around equilibrium `(1,1)`, a perturbation `X=1±3ε`, `Y=1±ε` grows at exponential rate `24` (`ε` increasing). The paper also gives an imaginary reaction realization using law of mass action and notes it is a simplification/idealization.
- **Supplied data:** continuous tissue geometry (ring/sphere/plane), diffusion coefficients and laws, reaction kinetics/mass-action, initial or stochastic perturbations, boundary conditions. `[B]` Turing instability is conditional on a supplied geometry and at least two reacting/diffusing species with the right kinetics/diffusivities; without intrinsic fluctuations a perfectly homogeneous state stays homogeneous. It produces a pattern, not a self-repairing or reproducing organization; no claim of derived geometry from a local causal fabric.

#### S6. Louie on Rosen's (M,R)-systems and closure to efficient causation — `[P]` (with dispute `[S]`)

- **Citation/version read:** A. H. Louie, "Any material realization of the (M,R)-systems must have noncomputable models", *Journal of Integrative Neuroscience* **4**(4) (2005) 423–436, DOI 10.1142/S0219635205000926. PDF read at https://ahlouie.com/wp-content/uploads/2015/09/louie-jin_noncomp-2005.pdf (37k chars; OCR).
- **Verified locators:** Definition 3.1 (mechanism: all models simulable); Theorems 3.1–3.5 (Rosen's model properties, as restated by Louie); **Theorem 3.6** ("There can be no closed path of efficient causation in a mechanism"); **Theorem 3.7** (closed path ⇒ not a mechanism); **Theorem 3.8(a)/(b)** (closed path ⇒ model that is not simulable; impredicative loop of inferential entailment ⇒ not simulable); Definition 3.2 (cell realizes an (M,R)-system); **Corollary 3.1** (any material realization of (M,R)-systems must have noncomputable models) and **Corollary 3.2** (a computable model cannot be an (M,R)-system); §4 (M,R definitions with `f∈H(A,B)`, `Φ∈H(B,H(A,B))`, `β=b̂⁻¹∈H(H(A,B),H(B,H(A,B)))`).
- **Caveats read/recorded:** Louie attributes Theorems 3.1–3.8 to Rosen's *Life Itself* (1991); we did not independently read Rosen's book. The claim is about **Rosen's specific definition** of mechanism/simulability and an impredicative closure structure, not a theorem of general local causal fabrics.
- **Dispute `[S]`:** a later literature gives computable formulations of closure to efficient causation (e.g., "A computable expression of closure to efficient causation", *J. Theor. Biol.* (2008), https://www.sciencedirect.com/science/article/pii/S0022519308006498; search-level, not read this pass). We do not adjudicate the dispute; for the program, Rosen/Louie is at most a **conceptual boundary on self-referential repair closure**, not a usable no-go theorem for well-founded finite local fabrics.

#### S7. Gánti's chemoton (secondary overview) — `[S]`

- Search-level overview of Gánti's chemoton (metabolism + template/information + boundary as mutually coupled self-producing subsystems; a minimal model, not an established theorem that all life must have those parts). URL: https://chemoton.com/index.php/en/books/the-principles-of-life-2003. Not primary-read; recorded only as a source of the transfer intuition that a self-maintaining unit may need distinct production/boundary/template roles. `[S]`

### 2.3 Distributed self-stabilizing systems and population protocols

#### S8. Dijkstra, *Self-stabilizing systems in spite of distributed control* — `[P]`

- **Citation/version read:** E. W. Dijkstra, *Communications of the ACM* **17**(11) (November 1974) 643–644. PDF read at https://courses.csail.mit.edu/6.852/05/papers/p643-Dijkstra.pdf (2 pp.; journal pagination 643–644).
- **Verified locators:** pp. 643–644 (whole short communication; no numbered theorem).
- **Exact content read:**
  - Model: connected graph, finite-state machine at each node; privileges are boolean functions of own state and neighbors; a **central daemon** selects one present privilege; a move updates the machine; global criterion "legitimate state".
  - Requirements (1)–(4): (1) at least one privilege present in each legitimate state; (2) every move in a legitimate state leads to a legitimate state; (3) each privilege present in at least one legitimate state; (4) any pair of legitimate states mutually reachable.
  - Self-stabilizing definition: regardless of initial state and regardless of privilege selected each time, at least one privilege is always present and the system is guaranteed to reach a legitimate state after finitely many moves.
  - Three constructs: **K-state machines (K>N)**; **three-state machines**; **four-state machines**; `N+1` machines numbered `0..N` on a ring; machine 0 is "bottom", machine N "top". For K-state: bottom `if L=S then S:=(S+1) mod K`; others `if L≠S then S:=L`. Legitimate states chosen as those with **exactly one privilege present**. Key observation quoted: "not all machines could be identical was the crucial one." Note 1 says "With a central daemon the relation K > N is sufficient."
- **Supplied data:** the ring size and **distinguished bottom machine** (symmetry breaking), central-daemon scheduler, legitimacy predicate, finite bound `K`.
- **Exact finite check `[E]`:** the lab enumerates the literal K-state ring for `N=1..4`, `K=2..5` with adversarial central-daemon choices. In this finite window the system stabilizes iff `K≥N` (not merely `K>N`): `(N,K)` stabilizing pairs `[1,2..5],[2,2..5],[3,3..5],[4,4..5]`; non-stabilizing `(3,2),(4,2),(4,3)`. Legitimate states are closed in all rows. This corroborates sufficiency for the tested cases and exhibits failure for smaller K; it is a finite-window observation, not a general necessity theorem and not a resolution of the paper's stated sufficient bound.

#### S9. Angluin, Aspnes, Eisenstat & Ruppert, *The computational power of population protocols* — `[P]`

- **Citation/version read:** D. Angluin, J. Aspnes, D. Eisenstat, E. Ruppert, "The Computational Power of Population Protocols", arXiv:cs/0608084v1 (PDF read at https://arxiv.org/pdf/cs/0608084v1; 114k chars). Related conference paper: Angluin, Aspnes, Eisenstat, "Stably Computable Predicates Are Semilinear", PODC 2006, pp. 292–299 (metadata/search-level; proceedings PDF fetch failed this pass).
- **Verified locators (arXiv version):** abstract and §1 (model, anonymous finite-state agents, two-way interactions on all-pairs network, global fairness); §4 fairness definition; §8.1 **Theorem 1**; §9 **Theorem 6** and **Corollary 7**; §15 **Theorem 39**.
- **Exact content read:**
  - Anonymous finite-state agents; two-way interaction; "stably compute a predicate of the multiset of their inputs"; a configuration is output-stable if output defined and every reachable configuration has same defined output.
  - **Fairness definition:** an execution `c_0,c_1,…` is fair if for all configurations `c'`, either there are infinitely many `j` with `c_j=c'` or there is `j` with `c_j \not\to^* c'`; this is a global fairness condition and implies a globally reachable configuration that occurs infinitely often must occur infinitely often. The paper notes this is an attempt to capture probability-1 properties in a probability-free model; a weaker local fairness condition is considered in §15.
  - **Theorem 1:** every semilinear predicate on `Pop(Σ)` is stably computable by a two-way population protocol.
  - **Theorem 6:** every predicate on `Pop(Σ)` stably computable in the Abstract Model (which includes two-way and queued transmission) is semilinear. **Corollary 7:** characterizes two-way/queued/one-way variants by corresponding semilinear/`SLIN∩coreMOD`/`COUNT*`/`COUNT¹` classes.
  - **Theorem 39:** under weak/local fairness even with unbounded states/message lengths, stably computable predicates are exactly those determined by the *set* of input values present (no multiplicity).
- **Supplied data:** complete all-pairs interaction graph (or declared one-way variant), global fairness, finite agent states, initial input multiset.
- **Boundary `[B]`:** finite-state anonymous pairwise interaction under all-pairs + global fairness has an exact expressiveness ceiling (semilinear); non-semilinear predicates (e.g., exact comparison) are impossible in that model; weak fairness collapses power. No repair/damage or open-ended type growth is covered.

#### S10. Gács, *Reliable Cellular Automata with Self-Organization* — `[P-a]`

- **Citation/version read:** P. Gács, "Reliable Cellular Automata with Self-Organization", *J. Stat. Phys.* **103**(1/2) (2001) 45–267, DOI 10.1023/A:1004823720305; arXiv:math/0003117v2 (corrected/strengthened, 231 pp.). Abstract and introduction/§1 overview read at https://arxiv.org/html/math/0003117v2 (20k chars; not theorem-numbered).
- **Exact content read (abstract/intro):**
  - Probabilistic cellular automaton with all local transitions positive; keeping a bit indefinitely is nontrivial; a 2D solution exists and yields a simple 3D discrete-time universal fault-tolerant CA; the technique does not solve 1D bit memory, lower-dimensional computation, or non-synchronized transitions directly.
  - The paper constructs an **asynchronous one-dimensional fault-tolerant cellular automaton** with "self-organization": the initial configuration need not encode an infinite hierarchy — it is built up over time. It organizes cells into blocks simulating a second automaton, whose cells form blocks simulating a third, etc.; the hierarchy is in "software" and must be under repair continuously; self-stabilization recovers from "a mess of arbitrary size and content." §1.4 overview lists correction by destruction and rebuilding from neighbors, hard-wired program, legalization, restoration property, self-stabilization, and asynchronous variable-time cells.
- **Boundary `[B]`:** existence of robust self-organization is a deep construction using blocks/hierarchy/positive-noise probabilities and probabilistic analysis; it does not show a simple local repair rule suffices, nor that such organization is generative (new types) in the program's sense. No theorem number quoted (not read).

### 2.4 Assembly theory

#### S11. Sharma et al., *Assembly theory explains and quantifies selection and evolution* — `[P]`

- **Citation/version read:** A. Sharma, D. Czégel, M. Lachmann, C. P. Kempes, S. I. Walker, L. Cronin, *Nature* **622** (12 October 2023) 321–328, DOI 10.1038/s41586-023-06600-9. PDF read at https://www.nature.com/articles/s41586-023-06600-9.pdf (12 pp.; text).
- **Verified locators:** abstract and pp. 321–323 (opening, "Assembly theory", "Assembly index and copy number", "The assembly equation"); no numbered theorems.
- **Exact content read:**
  - Object definition: finite, distinguishable, persists over time, breakable such that constraints to construct it from elementary building blocks are quantifiable. Copy number is foundational; multiple identical copies allow signatures of construction constraints to be measured.
  - Assembly space: start from elementary building blocks and recursively join to form new structures; formed objects are added back to the assembly pool and are available subsequently. **Assembly index `a_i`**: shortest number of recursive joining steps to generate object `i` from the basic building blocks; "the length of the shortest assembly pathway".
  - For any finite object, `a_i` is computable in finite time (finite number of possible steps); for molecules it can be estimated experimentally.
  - **Assembly equation (eq. 1):** `A = Σ_{i=1}^{N} e^{a_i} ((n_i−1)/N_T)`, where `A` is assembly of the ensemble, `a_i` assembly index of object `i`, `n_i` copy number, `N` number of unique objects, `N_T` total number of objects.
  - Claims: number of possible objects built at each step grows super-exponentially absent constraints; likelihood of finding more than one copy of an object decreases super-exponentially with increasing assembly index absent selection; "The assembly index on its own cannot detect selection, but copy number combined with the assembly index can"; high assembly index found in abundance gives evidence of selection.
- **Supplied data:** elementary building blocks, recursive join operation/assembly space, ensemble with copy counts, a random/forward-building null model used for the selection-evidence interpretation. `[B]` This is a definitional/measurement framework with probabilistic evidence claims, not a theorem that high `a_i` + copies implies selection in arbitrary worlds. It has no damage/repair or open-ended type generation; object persistence is assumed in the definition, not derived.

#### S12. Assembly-theory critiques and complexity — `[S]` (search-level)

- J. Jaeger, "Assembly Theory: What It Does and What It Does Not Do", *J. Mol. Evol.* **92** (2024) 87–92, DOI 10.1007/s00239-024-10163-2 (PubMed/Springer metadata only this pass). Critique theme (search-level): assembly index resembles reuse-based compression; high index + abundance does not by itself uniquely establish Darwinian selection; defenders reply assembly is not just description length.
- "Assembly theory and its relationship with computational complexity", *npj Complexity* (2025), DOI 10.1038/s44260-025-00049-9 (search-level). Report: decision version of assembly-index computation for a formal string-assembly problem is NP-complete via reduction from Vertex Cover; scope caveat that string results may not transfer to molecular assembly and the single-letter variable-length case connects to shortest addition chains (open complexity). Not primary-read; do not use as a theorem about all assembly-index calculations. `[S]`

### 2.5 Cellular automata, particles and universality

#### S13. Cook, *Universality in Elementary Cellular Automata* — `[P]`

- **Citation/version read:** M. Cook, "Universality in Elementary Cellular Automata", *Complex Systems* **15**(1) (2004) 1–40. PDF read at https://content.wolfram.com/uploads/sites/13/2018/02/15-1-1.pdf (40 pp.).
- **Verified locators:** §1 Overview (pp. 1–2); §2 Universal systems (pp. 2–3); §2.2 cyclic tag systems; §2.3 glider systems; later constructive sections (read via text search and opening).
- **Exact content read:**
  - Purpose: prove Wolfram's 1985 conjecture that **Rule 110** (binary, 1D, nearest-neighbor, synchronous) is capable of universal computation; implies many behavioral questions (whether a sequence occurs, whether behavior becomes periodic) are formally undecidable.
  - Rule 110 update table given: a cell in state 0 becomes 1 exactly when its right neighbor is 1; a cell in 1 becomes 0 just when both neighbors are 1 ("LeftLife").
  - "If a cellular automaton has fewer than two states ... or has two states but fewer than three cell values as arguments for F, then it is easy to show that universal behavior is impossible, so this result is the best possible in these regards."
  - Proof strategy: compile any Turing machine into Rule 110 via simulation of **cyclic tag systems** (known universal) and **glider systems** (moving points on a line). The paper is a constructive compiler; no numbered "Theorem" in the text. Universality requires an encoded initial condition/program supplied by the compiler.
- **Boundary `[B]`:** synchronous global update is supplied; universality is a property of the rule on infinite/encoded configurations, not self-maintenance or repair of an organization; Rule 110 has no damage model.

#### S14. Conway Game of Life glider — `[E]` plus `[S]`

- **Rule:** B3/S23 2D synchronous CA; a 5-cell glider. Primary literature not fetched this pass; the exact glider dynamics are verified in the lab `[E]`: 5 cells at every generation, exact period 4 with translation `(1,1)`; deleting one cell (centre of bottom row) yields 2 cells then empty by generation 2 (no recovery); a 2×2 block is a fixed still life.
- `[S]` Universality of Life via designed constructions (e.g., Rendell's Turing machine/universal Turing machine in Life, https://rendell-attic.org/gol/utm/index.htm, search-level, not peer-reviewed primary read here). Not used as a theorem.
- **Boundary `[B]`:** a glider is an exact periodic translating particle, not a self-maintaining organization: single-cell damage destroys it. "Persistence" by periodic motion and "damage repair" separate already in this simplest CA; universality does not imply sustained generative organization.

### 2.6 Causal-set and network models

#### S15. Surya, *The causal set approach to quantum gravity* — `[I]` (prior primary-verified)

- **Citation:** S. Surya, *Living Rev. Relativ.* **22** (2019) 5, arXiv:1903.11544v2. Prior Wave-4/6 ledger primary read `[I]`: causal set = locally finite poset (order = proto-causality); HKMM theorem (Thm 2.1 in Surya) for continuum spacetimes with manifold structure, dimension `>2`, future/past distinguishing; Myrheim–Meyer and Benincasa–Dowker are statistical estimators in a continuum approximation; Hauptvermutung open. Not re-fetched this pass; cite through prior verified ledger `[I]`.

#### S16. Bombelli, Henson & Sorkin, *Discreteness without symmetry breaking* — `[I]` (prior primary-verified)

- **Citation:** L. Bombelli, J. Henson, R. D. Sorkin, *Mod. Phys. Lett. A* **24**(32) (2009) 2579–2587, arXiv:gr-qc/0605006. Prior W6-H ledger `[I]`: **Theorem 1 (author PDF p. 4)**: for dimensions `n>1`, no measurable Lorentz-equivariant map `D: Ω→H` from Poisson sprinklings to the unit future timelike hyperboloid. Finite-valency graph consequence is an unnumbered prose corollary (§1 p. 3, conclusion p. 6), not a numbered corollary; scope caveats: countably infinite direction sets can be equivariant, boundary/curvature may supply directional information. Journal internal page map `[O]`. Not re-fetched this pass.

#### S17. Rideout & Wallden, *Spacelike distance from discrete causal order* — `[P]`

- **Citation/version read:** D. P. Rideout, S. Wallden, *Class. Quantum Grav.* **26** (2009) 155013, arXiv:0810.1768v3. HTML fetched at https://arxiv.org/html/0810.1768v3 (139k chars; abstract, §I, §III.1, §IV definitions and 2-link procedure inspected).
- **Verified locators:** abstract; §III.1 (timelike distance via longest chain length `L` and interval cardinality `N_⋄`, citing theorem `L/N_⋄^{1/d}→m_d` from [10] Brightwell–Gregory); §IV **Definition 1** (common future/past `J_c^±({x_i})=∩_i J^±(x_i)`); **Definition 2a** (past `n`-link of an `n`-element antichain: `y≺x_m` and no `z` with `y≺z≺x_m` for all `m`); **Definition 2b** (future `n`-link, similarly); §IV.1 2-link distance procedure; §V numerical results/conjecture.
- **Exact content read:**
  - Timelike distance is straightforwardly estimated from causal order (longest-chain/volume estimator under sprinkling).
  - Spacelike distance is "surprisingly difficult" because discreteness + local Lorentz invariance; they propose `n`-link constructions. For an unrelated pair `x,y`, select future 2-links, for each choose a past 2-link (or common-past element) minimizing timelike distance, average over all future 2-links → "2-link distance". They report numerical evidence that this defines a spatial nearest-neighbor relation and **conjecture** it extends to curved spacetime; they note the distance overestimates, requires 2-links to exist, and needs an ordering of terms/limit for infinite Minkowski.
  - The one explicit "Theorem" in the text is a continuum Minkowski algebraic relation for `d` equidistant points (`l_m^2` expression), not a discrete reconstruction theorem.
- **Boundary `[B]`:** causal order alone yields timelike estimators under sprinkling; extracting spacelike distance/geometry needs additional `n`-link constructions, dimension assumptions, numerical evidence, and conjectures. No exact intrinsic spacelike metric or dimension theorem from a finite causal order; no claim about our local causal fabric.

#### S18. Konopka, Markopoulou & Severini, *Quantum graphity* — `[P-a]`

- **Citation/version read:** T. Konopka, F. Markopoulou, L. Severini, "Quantum Graphity: a model of emergent locality", *Phys. Rev. D* **77** (2008) 104029, arXiv:0801.0861v2. Abstract fetched at https://arxiv.org/abs/0801.0861.
- **Exact abstract content:** background-independent model for emergent locality/spatial geometry/matter; states are dynamical graphs on `N` vertices; at high energy graph is highly connected with full symmetric-group permutation invariance; paper presents **evidence** that a low-energy phase breaks permutation symmetry and "appears to be ordered, low-dimensional and local"; free-energy consideration suggests thermodynamic stability under local perturbations; may give emergent U(1) gauge theory via string-net condensation; reformulated graph-theoretically.
- **Boundary `[B]`:** locality/dimension here are phase/evidence claims about a specific Hamiltonian graph model with supplied vertices/parameters; not derived from sustained computation/persistence, no exact theorem read, and low diameter/connectivity is not identified with spatial dimension.

---

## 3. Cross-domain synthesis: minimal assumptions, exact mechanisms, and what is supplied

| Domain / source | Operational unit | Minimal supplied data | Exact result or counterexample read | Does not supply |
|---|---|---|---|---|
| RAF / genRAF (`S1`) | molecule type, reaction, food set | `X`, reaction/catalysis scheme, food `F` | unique maxRAF contains all RAFs, poly-time; **Thm 2** genRAF existence iff first-stage RAF nonempty, unique maximal genRAF; RAF non-genRAF example; maxRAF non-generative while subRAF generative | dynamics, damage, repair, space, new types |
| Chemical organizations (`S2`) | species set, reaction stoichiometry | `M`, `R`, flux/presence semantics, threshold `Θ` | **Thm 1** fixed point ⇒ organization (needs `ẋ=Mv(x)`, threshold); converse fails (`{a,b}` organization without fixed point); lattice only for consistent reaction systems; general systems may fail lattice | repair/damage, locality, observation, generativity |
| Autopoiesis (`S4`) | component production network + boundary | component interaction specificities, linkage, mobility, decay, 2D grid/motion | characterization schema: boundary produced by dynamics that creates conditions for that dynamics; unity persists under turnover; organization not embodied in component properties | existence/necessity theorem, selection, reproduction, generality beyond model |
| Turing morphogenesis (`S5`) | morphogen concentrations on tissue geometry | continuous geometry, diffusion coefficients, reaction kinetics, random perturbations | homogeneous equilibrium unstable under appropriate reaction-diffusion; two-cell example drift rate 24; six instability forms; stationary waves | organization, reproduction, repair, derived geometry, clock-free local rule |
| Rosen/Louie (`S6`) | (M,R) relational system; efficient-cause closure | Rosen's definitions of mechanism/simulable; mappings `f,Φ,β` | Theorems 3.6–3.8 / Cor. 3.1: closed path of efficient causation ⇒ non-simulable model (within Rosen's definitions); disputed by computable closure formulations `[S]` | general causal-fabric theorem; contested as stated |
| Dijkstra (`S8`) | finite-state machine, privilege, daemon | graph/ring, distinguished bottom machine, central daemon, legitimacy predicate | self-stabilizing definition; K-state, 3-state, 4-state constructs; "not all machines could be identical" crucial; `[E]` finite K≥N in window | anonymity, arbitrary local rules, repair of arbitrary damage, generativity |
| Population protocols (`S9`) | anonymous finite-state agent, pairwise interaction | all-pairs complete interaction graph, global fairness, finite states | **Thm 1** semilinear ⇒ stably computable; **Thm 6** stably computable ⇒ semilinear; **Thm 39** weak fairness ⇒ only presence/absence of input symbols | bounded-degree/geometric carrier power, damage/repair, new types |
| Gács (`S10`) | cell state, probabilistic local transitions | 1D array, positive local noise, hierarchical block construction, asynchronous schedule | abstract: asynchronous 1D fault-tolerant self-organizing CA; hierarchy built up over time and under repair; 2D/3D reliable computation context | simple local rule, generativity, geometry derivation |
| Assembly theory (`S11`) | object, assembly path, copy number | elementary building blocks, recursive join operation, assembly pool, ensemble/copy counts, random null model | `a_i` shortest recursive joining steps; eq. `A=Σ e^{a_i}((n_i−1)/N_T)`; index alone doesn't detect selection; index computable for finite object; `[S]` NP-hard for formal strings | repair/dynamics, selection theorem without null assumptions, generativity |
| CA/gliders (`S13`,`S14`) | cell state, neighborhood update, particle | binary/2D states, synchronous global update, encoded initial condition | Rule 110 universal (simulates cyclic tag systems); minimality of 2 states/3 arguments; `[E]` glider period 4/shift (1,1), single deletion kills it; block still life | repair, asynchronous local robustness, self-maintenance, derived geometry |
| Causal sets (`S15`–`S17`) | event, causal order, interval | locally finite poset; continuum sprinkling/density; `n`-links; brightness/volume estimators | order yields timelike estimators under sprinkling; `[I]` HKMM conditional continuum theorem; BHS no finite-valency Lorentz-equivariant graph; `[P]` 2-link spacelike proposal/numerical evidence/conjecture | spacelike metric theorem, dimension/curvature, conflict/branching, quantum gravity |
| Quantum graphity (`S18`) | vertex/edge graph state | dynamical graph on `N` vertices, Hamiltonian/parameters, low-energy phase | abstract evidence for low-energy ordered local phase; high-energy high connectivity/permutation symmetry | exact theorem, derivation from persistence, physical claim |

**Cross-cutting minimal-assumption lessons `[H]`.**

1. **Closure/self-maintenance is a fixed-point/flux/existence property relative to a *supplied* production scheme.** It is useful and exact, but every source supplies the reaction types/stoichiometry/food set or the component interaction properties. None derives the scheme from the fabric.
2. **Persistence under motion/periodicity is distinct from repair under damage.** Glider/block/Rule 110 show exact persistence and universal computation with zero repair; organism/autopoiesis/Gács show maintenance requires turnover/redundancy/hierarchy. A test design must include damage, not only trajectories.
3. **Liveness without a global clock requires explicit fairness and symmetry breaking.** Dijkstra has a distinguished machine/central daemon; population protocols require global fairness (and all-pairs); Gács builds a hierarchy under probabilistic noise; Turing needs random perturbations. No source obtains these from a local rule alone.
4. **Selection/novelty is never a theorem of the structural mechanism alone.** RAF/genRAF separates maintenance from generativity; assembly theory separates index from copy-number evidence under a null model and has contested selection claims; autopoiesis defines organization without reproduction/evolution. The program's distinction between logical viability and selection (DIRECTION.md) is preserved by every source.
5. **Geometry is either supplied or statistical/phase-level, not derived from sustained organization.** Turing supplies tissue geometry/diffusion; causal sets supply an order plus sprinkling/continuum assumptions for estimators; BHS obstructs finite-valency Lorentz-equivariant graphs; quantum graphity's locality is a model phase; gliders live on a supplied synchronous lattice.

---

## 4. Concrete transfer hypotheses for a local causal-fabric model (`[H]`)

Each hypothesis is a **design target**, not a source theorem. Every one states supplied data and a failure criterion; none claims novelty over the cited sources.

### H1 — Algebraic-chemistry closure as a local consumptive event fabric (from S1/S2)
- **Transfer:** Represent event occurrences/types as molecules; local consumptive events as reactions `A→B` with stoichiometry; closure and self-maintenance/flux as organization predicates. Test whether a local event fabric can realize an organization without a supplied global stoichiometric matrix — or whether stoichiometry must be declared/supplied at the interface.
- **Supplied:** reaction/event grammar, food/inflow symbols, observation map, threshold/flux semantics.
- **Test:** take the Dittrich Example 2 scheme and W7-K `CRS_neg/CRS_pos` as finite exact controls; add a damage schedule deleting local occurrences and ask whether the organization regenerates. Measure (i) closure under enabled local events, (ii) nonnegative net production flux, (iii) recovery after deletion.
- **Expected boundary/failure:** in the static CRS, maintenance closure does not imply genRAF (`S1`); in Dittrich, organizations need not have fixed points (lab `[E]`); flux existence is a static certificate, not a dynamical repair guarantee. If no local event can produce a missing type, the organization dies; if all production is supplied by external food, the "organization" is an input relabeling.

### H2 — Clock-free self-stabilization requires an asymmetry and a fairness/scheduler assumption (from S8/S9/S10)
- **Transfer:** On a finite local carrier, self-stabilization to a legitimate configuration under adversarial local moves is achievable without a global clock, but the source construction uses a **distinguished bottom machine** and a central daemon; population protocols use all-pairs interactions + global fairness; Gács uses a hierarchical block construction + positive noise.
- **Test design:** ring/path carrier with a declared anchor partition; literal K-state Dijkstra rule; exact finite enumeration of reachable states for `N≤4, K≤5` (already `[E]`); then remove the anchor (all machines identical) and/or weaken fairness to local fairness; compare convergence; match with anonymous-ring view equivalence inherited from W2/W6. Compare path vs expander carriers under matched degree and protocol.
- **Failure criteria:** if anchor is removed, symmetry cannot be broken (anonymous impossibility); if fairness is weakened, predicate power collapses to set-presence (`Thm 39`); if K below finite threshold, non-legitimate cycles remain (lab). No claim that Dijkstra/Gács is generativity.

### H3 — Semilinear ceiling for finite-state pairwise consumptive interaction (from S9)
- **Transfer:** In a local consumptive fabric where finite-state tokens interact pairwise, with a declared all-pairs/complete-mixing assumption and global fairness, stably computable predicates from the initial count vector are exactly semilinear (`Thm 1`, `Thm 6`). This gives an exact **expressiveness boundary** for W11-A/C worlds that try to count or compare unbounded quantities with fixed finite local state.
- **Test design:** implement threshold/modulo predicates on small token populations (exact finite reachability for small `N`), and attempt a non-semilinear predicate (exact equality/ordering) with a declared cap; verify failure via the finite-state argument or exhaustive reachability for small caps. Compare all-pairs vs bounded-degree geometric carrier; if the carrier is not complete, the semilinear theorem's hypotheses are not met — record the gap, do not import the conclusion.
- **Failure criteria:** no global fairness, bounded degree, one-way messaging, or unbounded local state each changes the class; low-diameter is not the same as all-pairs; finite-state cap means unbounded exact counting is impossible.

### H4 — Autopoietic closure as a test schema, not a theorem (from S4)
- **Transfer:** Use Varela et al.'s characterization as an **operational test schema** for a candidate local unity: (a) identifiable boundary generated by interior dynamics; (b) components produced by the network; (c) the boundary conditions enable the production dynamics; (d) continuous turnover replaces decaying components; (e) disruption of the production network disintegrates the unity; (f) the unity compensates a declared class of perturbations.
- **Supplied/declared:** component interaction specificities (linkage, mobility, decay), boundary predicate, perturbation class, time horizon.
- **Test design:** build a minimal 2D/local event fabric analog of the Varela model (links + substrate + catalyst); implement decay and boundary replacement; test damage to boundary links and check whether interior production repairs the enclosure without a supplied repair template; run controls with the boundary formation disabled or component specificity shuffled.
- **Failure criteria:** if boundary is a supplied static set of sites, the autopoietic condition is vacuous; if decay/production rates are such that the enclosure cannot regenerate, it disintegrates (the paper's allopoietic/decay case); the schema has no necessity theorem and no generativity claim.

### H5 — Reaction-diffusion pattern formation requires supplied geometry, diffusion asymmetry, and perturbations (from S5)
- **Transfer:** A local fabric with two token types that react and move/diffuse can destabilize a homogeneous state into a spatial pattern if the morphogen kinetics and diffusivity ratio satisfy Turing's conditions; the pattern is a candidate example of *spontaneous symmetry breaking* in a local causal world.
- **Supplied/declared:** carrier graph/geometry, two or more token types, reaction rules, diffusion/movement rates (must differ), a perturbation source (endogenous stochasticity or declared noise), observation coarse-graining.
- **Test design:** finite graph with two-type reaction-diffusion; start homogeneous; add one-token perturbation; compare with equal diffusivities and single-type controls; enumerate attractors for small graphs; then damage the pattern and measure whether it returns to the same pattern (it generally will not; a different pattern or homogeneous state results).
- **Failure criteria:** no perturbation → homogeneous state invariant; no differential diffusion or unstable kinetics → no pattern; pattern persistence ≠ repair of a specified organization; graph carrier is supplied and is not derived geometry; no claim about biological morphogenesis.

### H6 — Finite repair closure vs impredicative (M,R) closure (from S6, W10-J `[I]`)
- **Transfer:** A self-maintaining organization with repair may require a dependency cycle from object to repair machinery to object; Rosen/Louie formalize a strong version (closed path of efficient causation) and claim non-simulability. For a well-founded finite local causal fabric, W10-J's finite supporter/interface cap (`b` bits → at most `2^{2^b}` binary role functions) is the program's exact finite analogue: unbounded semantic repair roles require growing supplied support or unbounded interface/state, not an impredicative miracle.
- **Test design:** attempt a finite local repair architecture where repair events are themselves produced/maintained by the organization; measure the dependency graph for cycles; distinguish a well-founded production DAG with a supplied repair template from a genuinely cyclic dependency; test whether removing the supplied template destroys repair.
- **Failure criteria:** if the formalization forbids all finite well-founded presentations, it cannot be realized in the program's event fabric; if a supplied template or external oracle is present, closure is relocated, not derived. Do not cite Louie's noncomputability claim as a theorem about causal fabrics; record the dispute `[S]`.

### H7 — Assembly depth + multiplicity as a multi-dimensional cumulative profile (from S11/S12)
- **Transfer:** Use assembly-index-like **construction depth relative to declared elementary event types and join operations**, together with multiplicity/copy count, as one coordinate in an organization profile — not a single scalar. The source's `a_i`, assembly equation, and `[S]` complexity result give exact definitions and a warning about computational cost.
- **Supplied/declared:** elementary building blocks/event types, join/rewrite rules, assembly pool reuse convention, supporter budget, ensemble/copy counts.
- **Test design:** on a local turnover/assembly fabric, define shortest join depth from the initial seed and supporter budget; measure (i) persistence under deletions, (ii) repair closure, (iii) depth growth relative to budget, (iv) copy-number/multiplicity; compare against controls: static tower, shuffled-copy padding, raw noise, preprogrammed sequences, and a no-join control. Use a random/null model only if declared; do not turn high depth + copies into a selection claim.
- **Failure criteria:** finite object => depth computable in finite time (source), but exact computation may be NP-hard for formal string assembly `[S]`; depth alone does not detect selection; high depth with one copy has no copy-number signal; a scalar assembly score can reward preprogrammed towers or padded copies (compare W10-A's meaningful-regularity/padding counterexample `[I]`).

### H8 — Glider/CA as positive persistence control and repair negative control (from S13/S14)
- **Transfer:** Use synchronous CA gliders/still lifes as exact **positive controls** for local persistence and causal reach, and as **negative controls** for repair/generativity: periodic motion survives indefinitely without damage but dies under a single-cell perturbation; Rule 110 universality shows local rules can be computationally universal with designed encoding.
- **Test design:** exact finite Life runs `[E]` (glider period 4, shift (1,1); deletion kills; 2×2 block fixed); then map the same glider pattern onto an asynchronous local update schedule and test persistence; compare with a repair-capable structure under the same deletion schedule. For Rule 110, test whether universality survives asynchronous update or finite damage (expected: no; record rather than assume).
- **Failure criteria:** synchronous global update is a supplied global clock; universality requires an encoded initial condition; no repair or self-maintenance follows; do not treat glider as an object with a boundary or identity through replacement.

### H9 — Derived causal geometry: order gives timelike estimators, not spacelike metric or dimension (from S15–S18)
- **Transfer:** In a local causal fabric, use intervention/response order and repair cones to define operational causal distance/horizons; compare path/grid vs expander carriers under matched local rules. Causal-set results warn: order alone supports longest-chain timelike estimators under sprinkling/density assumptions; spacelike distance required a 2-link construction with numerical evidence/conjecture; BHS obstructs finite-valency Lorentz-equivariant graphs on sprinklings; quantum graphity's locality is a phase claim.
- **Test design:** build two carriers (degree-matched path/grid vs expander/small-world), run the same local organization/repair task, measure intervention cones, repair horizons, causal reach, and common-fabric response; check whether low diameter changes coordination but not geometric dimension; no metric supplied.
- **Failure criteria:** do not identify graph connectivity with curvature or low diameter with dimension; do not infer spacelike geometry from order alone; any dimension/curvature/Lorentz claim requires explicit additional axioms and is outside this lane.

---

## 5. Concrete finite test designs (W11-A/B/C/D/F handoff)

These are suggested designs, not executed here except the W11-J lab `[E]`.

### Design D1 — Static closure vs staged generative closure vs repair (from S1/S2, W7-K `[I]`)
- **Declared realization class:** finite local consumptive event system on a graph; event types `X`, reaction scheme `R`, food set `F`; observer sees local multisets at a declared view.
- **Controls:** W7-K `CRS_neg` (unique maxRAF non-generative) and `CRS_pos` (genRAF exists); Dittrich Example 2 (all four subsets organizations, `{a,b}` no fixed point).
- **Interventions:** delete up to `f` event tokens in a declared support; fair local enablement; no global clock.
- **Observables:** organization closure; flux witness existence (exact rational); genRAF sequence existence; recovery of deleted support; number/types of new event types generated relative to seed/supporter budget.
- **Success/boundary:** a positive family where repair + staged genRAF-like growth occurs; boundary if static closure alone never repairs; failure if the scheme is hard-coded to the target organization.

### Design D2 — Clock-free self-stabilization and symmetry breaking (from S8/S9/S10)
- **Declared class:** finite ring/path carrier; K-state local machines; central daemon; declared anchor or anonymous.
- **Controls:** literal Dijkstra K-state rule `[E]` for `N≤4,K≤5`; repository of reachability graphs; anchor-on vs anchor-off; path vs expander with matched degree.
- **Observables:** legitimate-state fraction, non-legitimate cycles, convergence length; damage schedules (reset arbitrary states, deletion of anchor); fairness variants (global vs local).
- **Success/boundary:** exact finite witness of convergence with anchor; boundary without anchor (symmetry); boundary under local fairness (population protocol `Thm 39`); no claim of generativity.

### Design D3 — Pattern formation vs pattern repair (from S5)
- **Declared class:** finite graph with two token types and reaction/movement rules; homogeneous initial condition plus declared noise; synchronous or fair asynchronous update.
- **Controls:** equal diffusivity, single type, no perturbation, shuffled reaction rates.
- **Observables:** nonuniformity measure, attractor count, restored-pattern indicator after damage, number of distinct attractors from different seeds.
- **Success/boundary:** pattern from homogeneous state; boundary: multiple attractors/damage does not return to same pattern, so pattern ≠ repaired organization; supplied graph is not derived geometry.

### Design D4 — Multi-dimensional organization profile with assembly-like depth (from S11, W10-A/B/J `[I]`)
- **Declared class:** local turnover/assembly fabric; seed types; join/consume rules; supporter budget `b`; declared intervention/damage class.
- **Profile coordinates (multi-dimensional, not scalar):** persistence under interventions; repair-closedness under declared deletion; cumulative construction depth relative to seed/budget; multiplicity/copy profile; causal reach/coordination cost; observer-view recoverability.
- **Controls:** static tower; checksum/duplication padding; raw noise; preprogrammed sequence; shuffled-copy ensemble; no-join control.
- **Success/boundary:** a positive family improving multiple coordinates without supplied target module; boundary if every coordinate is achievable by a control or a scalar tradeoff; failure if the design encodes the target organization in the rule.

### Design D5 — Glider and still-life controls for persistence vs repair (from S13/S14)
- **Declared class:** Life B3/S23 on a finite grid (supplied synchronous clock); asynchronous update variant; Rule 110 on finite/infinite tape with encoded program.
- **Observables:** exact period/translation (`[E]`: glider period 4, shift (1,1), 5 cells; block fixed); survival after one-cell deletion (`[E]`: glider dies); output error after asynchronous update; universality requires encoded program.
- **Success/boundary:** establishes a clean positive control for local persistence/reach and a negative control for repair; no organization/generativity claim.

### Design D6 — Derived operational geometry across geometric vs low-diameter carriers (from S15–S18, W11-D)
- **Declared class:** matched-degree path/grid vs expander/small-world carrier; same local consumptive/repair rule.
- **Observables:** intervention cones, repair horizon (minimum resources for restoration), causal reach, response of accessibility to addition/deletion of persistent structures; observer-relative vs external views.
- **Success/boundary:** exact inequalities/tradeoffs under declared budget; boundary if low diameter merely speeds coordination; no metric/dimension/curvature claim; causal-set/quantum-graphity material is conditional analogy only `[H]`.

---

## 6. What does not transfer — refused transfers and exact guards

1. **RAF/organization closure → dynamics/repair/generativity.** `S1` Theorem 2 and the non-generative maxRAF example show maintenance closure does not give generative closure; `S2` Theorem 1 has no converse and gives no damage dynamics. Do not present a static closure certificate as sustained organization.
2. **Autopoiesis → necessity theorem or biological conclusion.** `S4` is a characterization/model; every component property (specificity, linkage, mobility, decay) is supplied, and reproduction is explicitly not constitutive. Do not claim it proves life's organization or generativity.
3. **Turing instability → derived geometry or organism.** `S5` requires supplied tissue geometry, diffusion coefficients, reaction kinetics, and fluctuations; it produces patterns, not repair or reproduction; the paper calls the model a simplification/falsification.
4. **Rosen/Louie noncomputability → general causal-fabric no-go.** `S6` rests on Rosen's specific mechanism/simulability definitions and impredicative closure; the claim is disputed by computable-closure formulations `[S]`; for well-founded finite local fabrics the relevant obstacle is the program's finite supporter/interface cap (W10-J `[I]`), not an imported theorem.
5. **Dijkstra/Gács → anonymous clock-free self-repair from nothing.** `S8` uses a distinguished bottom machine/central daemon; `S10` uses a deep hierarchical block construction and probabilistic noise (abstract-level); no global-clock-free anonymous ring or simple local rule is established. Finite `[E]` result is a bounded window.
6. **Population protocols → general local carrier expressiveness.** `S9` is exact for the all-pairs two-way model under global fairness; bounded-degree, one-way, or weak-fairness variants change the class (and `Thm 39` collapses power). The theorem is a *boundary* on finite-state pairwise counting, not a positive generativity result.
7. **Assembly index/equation → selection theorem or single-scalar organization measure.** `S11` itself says index alone cannot detect selection; the equation is a measurement proposal; `[S]` NP-hardness applies to a formal string-assembly decision problem with scope caveats; copy-number evidence depends on a declared null model. No repair, dynamics, or generativity theorem.
8. **Glider/Rule 110 universality → sustained organization.** `S13`/`S14` use synchronous global update and encoded initial conditions; `[E]` shows a single-cell deletion kills the glider; still life is fixed but not generative. Periodic motion/universality ≠ repair, identity through replacement, or open-ended organization.
9. **Causal sets/quantum graphity → derived spacetime geometry.** `S15`–`S17`: causal order gives timelike estimators under sprinkling/continuum assumptions; spacelike distance is a 2-link proposal with numerical evidence/conjecture; BHS obstructs finite-valency Lorentz-equivariant graphs; `S18` is a phase/evidence claim in a specific model. No dimension/curvature/Lorentzian/physical claim; low diameter ≠ dimension; graph connectivity is not curvature.

---

## 7. Exact finite lab evidence `[E]`

**Location:** `experiments/computation_as_spacetime/wave11/W11_J_cross_disciplinary/w11j_lab.py`; output `.../results.json`.

**Command run (from worktree root):**

```bash
PYTHONDONTWRITEBYTECODE=1 python3 experiments/computation_as_spacetime/wave11/W11_J_cross_disciplinary/w11j_lab.py
```

**Recorded results:** `ALL_CHECKS_PASS: True` (8/8 checks).

- **Life glider (B3/S23, exact finite evolution):** 5 cells at each of generations 0–4; generation 4 is the initial 5-cell pattern translated by `(1,1)` (`glider_period4_translation: true`). Deleting the bottom-row centre cell gives populations `[2,0,0,0,0,0]` over generations 1–6 (dies out; no recovery). A 2×2 block is fixed (`block_still_life_fixed: true`). These are exact for the declared Life rule on the finite pattern; not a theorem about all CA.
- **Dijkstra K-state ring (literal 1974 rules, adversarial central daemon):** over `N=1..4`, `K=2..5`, legitimate states (exactly one privilege) are closed in all rows; the finite-window check stabilizes iff `K≥N`. Stabilizing pairs: `(1,2..5)`, `(2,2..5)`, `(3,3..5)`, `(4,4..5)`; non-stabilizing pairs: `(3,2)`, `(4,2)`, `(4,3)`. This is finite corroboration of `K>N` sufficiency in the window and a sharper `K≥N` pattern; no general necessity claim, and no claim about the paper's scheduling conventions beyond the literal rules.
- **Dittrich Example 2:** all four subsets `{∅,{a},{b},{a,b}}` are closed and self-maintaining organizations (exact rational flux witnesses recorded); ODE `ẋ_1=x_1−x_1^2`, `ẋ_2=x_2−x_2^2−x_1x_2` has fixed points `(0,0),(0,1),(1,0)`; all are instances of organizations, and organization `{a,b}` has no fixed point with both coordinates positive (`chem_org_ab_no_fixed_point: true`). Exact rational arithmetic.
- **Hashes (this pass):** `w11j_lab.py` SHA-256 `a3da93e9155625a4197ad12ada88dbb7732d0bb5efbc1efe8c5f3cfa37aa17ed`; `results.json` SHA-256 `a8184595ff56e7615a9d7f3770c7c55331760fae00e4e82fd022bc860a763004`.

**Limits of the lab:** finite windows only (Life pattern; `N≤4,K≤5`; 2-species Example 2); no asymptotic proof; no biological/physical claim; no randomness or wall-clock dependence. The lab is `[E]` corroboration for the transfer ledger, not a new theorem.

---

## 8. Files, commands, residual risks `[O]`

### Files created (only these; no prior file modified; no commit; no staged files)

- `notes/computation_as_spacetime/wave11/W11-J_cross-disciplinary_transfer.md` (this file)
- `experiments/computation_as_spacetime/wave11/W11_J_cross_disciplinary/w11j_lab.py`
- `experiments/computation_as_spacetime/wave11/W11_J_cross_disciplinary/results.json`

### Commands run (relative to worktree root)

```bash
PYTHONDONTWRITEBYTECODE=1 python3 experiments/computation_as_spacetime/wave11/W11_J_cross_disciplinary/w11j_lab.py
git status --short
sha256sum experiments/computation_as_spacetime/wave11/W11_J_cross_disciplinary/w11j_lab.py experiments/computation_as_spacetime/wave11/W11_J_cross_disciplinary/results.json
```

### Residual risks and open items `[O]`

1. **Not every source was primary-read to theorem/page depth:** Gács (`S10`) and quantum graphity (`S18`) are abstract/overview `[P-a]`; Surya/BHS are inherited prior primary reads `[I]`; Jaeger, npj Complexity, minimal-RAF hardness, Life universality, Gánti, and the computable-closure literature are `[S]`; the Assembly Theory selection dispute is not adjudicated.
2. **Primary-text caveats:** Dijkstra's OCR says `K>N` in the solution heading and Note 1; the finite `[E]` check finds `K≥N` in its window. This is recorded, not resolved as a historical/version claim. Dittrich `S2` is the 2005 arXiv v1 (12 January 2005; journal version 2007) and the 7-page PDF read this pass is headed 22 June 2005; publication pagination/theorem numbers in the later journal version are not verified against the journal text. Louie `S6` is a commentary/derivation restating Rosen; Rosen's book was not read.
3. **No general necessity theorem:** none of the mechanisms is shown necessary for sustained generative organization; every source has supplied data; the transfer hypotheses H1–H9 are designs, not results.
4. **No geometry or physical claim:** causal-set/network material is conditional analogy; no metric, dimension, curvature, Lorentz, quantum-gravity, agency, or selection claim is made; low diameter is not dimension; graph topology is supplied.
5. **Finite lab scope:** the lab covers only small finite cases; it does not prove population-protocol semilinearity, Gács self-organization, autopoiesis, morphogenesis, or assembly complexity; it is corroboration only.
6. **Timebox:** this lane ran under the Wave-11 hard timebox; searches were targeted rather than exhaustive. Unfetched/blocked primary items are recorded with `[S]`/`[O]`; do not upgrade them to `[P]` without reading.

*No novelty or priority is claimed for any cited theorem or definition. The lane's contribution is the structured primary-vs-secondary ledger, the exact transfer/failure classification, the explicit supplied-data accounting, and the finite `[E]` controls.*
