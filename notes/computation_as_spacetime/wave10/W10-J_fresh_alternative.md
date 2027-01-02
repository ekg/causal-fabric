# W10-J — Fresh independent formulation: boundary–intervention spectator support, role capacity, and repair-information boundaries

*Wave-10 lane J. Derivation order: §§1–4 were derived directly from `DIRECTION.md`, `COMPUTATION_AS_SPACETIME_PROGRAM.md`, `notes/computation_as_spacetime/orientation.md` and the problem statement in `WAVE10_BRIEF.md`, before consulting `manuscript_causal_fabric.md` (Draft 0.9), `notes/computation_as_spacetime/wave9/SYNTHESIS_WAVE9.md`, or any Wave-6/7/8 synthesis. §5 is the required post-derivation comparison. No prior file is edited; no commit was made.*

## 0. Stage orientation record (per `AGENTS.md`, citing `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** What must a causal fabric possess for coherent, extended, *sustained generative* computation — distinctions maintained, transformations continuing, new organization arising and interacting without annihilation under intervention/resource constraints — and which global structures are compatible with local computational relationships? Wave 10 attacks the escape routes left by the Wave-9 class-indexed obstruction to the anti-spectator program. This lane asks a prior question: *what, if anything, can "anti-spectator"/constructional dependence mean as a property of a fabric, once supplied support and law are distinguished from derived structure?*

2. **Alternative explanations and assumptions held open.** The lane keeps order-first causal fabrics, operational/interventional semantics, presentation-relative vs completed-fabric properties, and law-relative vs absolute spectator notions separate. It assumes **no** global clock, foliation, metric, dimension, lattice, topology, observer frame, physical substrate or quantum-gravity structure. It declares exactly one specialization for the exact lab: finite well-founded DAG causal fabrics over a two-symbol label set with a finite local rule basis; the general theorems state their finite-interface and well-foundedness hypotheses explicitly. A spectator may be any external supplier of boundary values and/or local rules; the lane does not assume that "spectator" can be defined without a declared supporter class.

3. **What counts as conceptual advance, boundary result, or failure.** *Advance:* a sharp characterization of what anti-spectator generativity could mean, with an exact theorem/counterexample/lab that changes the next cycle's formulation. *Boundary:* an exact obstruction or no-go naming the dropped hypothesis, law class or supporter budget. *Failure:* a theorem or event count presented as progress; claiming a positive anti-spectator witness from a finite gadget; installing a supplied parameter as emergent; or restating counting/data-processing without a consequence for the formulation. **This lane's honest outcome is a boundary result plus an exact finite lab, not a positive anti-spectator witness.**

4. **Avoiding proxy progress.** The load-bearing test is whether the results constrain what any W10-A/B/W9-A escape-route witness can be: they must relocate "spectator" to a declared law/supporter class, must pay for semantic novelty in supplied boundary capacity or an unbounded observation interface, and must account for repair records as surviving support. The number of truth tables, presentations or checks below is verification hygiene only.

5. **Unresolved and redirection preview.** Absolute spectator elimination is shown vacuous (Theorem 3). The useful reformulation is **law-/support-relative**: compare how much supplied support a class of fabric presentations requires for an organization, what role diversity a finite support can carry (Theorem 1 and Corollary 1.1: at most \(2^{2^b}\) binary roles for \(b\) supplied bits), and what repair can preserve without surviving records (Theorem 2). This redirects the anti-spectator question from "can a fabric generate organization without a spectator?" to "which supporter classes/budgets admit which organization at which distortion?" — a relative tradeoff question. Whether a non-vacuous relative positive witness exists in a useful law class remains `[O]`.

**Evidence labels used here.** `[P]` proof sketch/derivation in this note; `[D]` definition or direct consequence; `[L]` exact finite lab computation; `[I]` independent from-scratch check; `[H]` deterministic/hash readback; `[S]` declared supplied hypothesis; `[B]` boundary/obstruction; `[O]` open; `[E]` external empirical/secondary (not load-bearing). All numeric claims in §§2–4 are exact integers from the stdlib lab (`experiments/computation_as_spacetime/wave10/W10_J_fresh_alternative/`).

---

## 1. Fresh formulation: boundary–intervention causal fabrics and spectator support

The starting point is operational: a distinction exists when two admissible histories are separated by some intervention/observation context (`DIRECTION.md`: "If two histories are distinguishable by some common future intervention, an admissible realization must preserve enough information to account for that distinction"). Sustained organization requires distinctions to persist under interventions. The formulation below does not begin with configurations, slices, carriers or semantic closure; it begins with **where a causal fabric's distinctions come from** and **what interventions can do to them**.

### 1.1 Definitions

**Definition 1.1 (Well-founded finite-interface causal fabric presentation).** A *presentation* is a tuple
\[
P=(E,\prec,\{D(v)\}_{v\in E},\{\rho_v\}_{v\in E},C,\sigma_C)
\]
where:
- \(E\) is a set of events and \(\prec\) a strict partial order (causal precedence); no global clock, metric, dimension or topology is assumed;
- for each \(v\in E\), \(D(v)\subseteq\{u:u\prec v\}\) is a **finite** set of causal predecessors on which \(v\)'s local rule depends (the *finite-interface hypothesis* `[S]`; dropping it is a stated scope boundary, see §4);
- \(\rho_v:\Sigma^{D(v)}\to\Sigma\) is a local rule into a finite or infinite label set \(\Sigma\);
- \(C\subseteq E\) is the set of **supplied events** and \(\sigma_C:C\to\Sigma\) their supplied labels; \(\prec\)-minimal events must lie in \(C\); for \(v\notin C\), \(D(v)\neq\varnothing\) and \(\sigma(v)=\rho_v(\sigma|_{D(v)})\).

The **completed fabric** is \(F(P)=(E,\prec,\sigma)\), where \(\sigma:E\to\Sigma\) is the state assignment. The **spectator support** of \(P\) is the supplied data \((\rho,C,\sigma_C)\) — everything besides the naked causal order. A `const` rule at a non-minimal event is allowed and models a spectator supplying that event's state independently of its causal past; this is exactly how a preprogrammed supply is represented.

**Definition 1.2 (Distinction and organization).** An *observation context* is a finite local intervention/probe whose outcome is a function of \(\sigma\) on a finite set of events (interventions may condition on internal events). A *distinction relative to support \(\Sigma^C\)* is a pair of supplied histories \(c,c'\in\Sigma^C\) separated by some observation context; the joint observation map partitions \(\Sigma^C\) into equivalence classes. An *organization* is a set of such distinctions jointly maintained under a declared intervention class.

**Definition 1.3 (Presentation-relative anti-spectator; law-relative).** For a declared class \(\mathcal{L}\) of admissible rules/laws and a declared supporter budget (e.g. \(|C|\), description length within \(\mathcal{L}\), or observation-interface size), \(P\) is *anti-spectator relative to \((\mathcal{L},\text{budget})\)* if its organization is not achievable from a strictly smaller budget in \(\mathcal{L}\). Absolute (class-free, budget-free) anti-spectator is defined below only to show it is empty.

### 1.2 Theorem 1 — Spectator determination and no-new-distinction `[P]`

**Theorem 1.** Let \(P=(E,\prec,\{D(v)\},\{\rho_v\},C,\sigma_C)\) be a well-founded presentation (every nonempty subset of \(E\) has a \(\prec\)-minimal element) with finite \(D(v)\). Then:
1. *(Determination.)* \(\sigma\) exists and is uniquely determined by \((\rho,C,\sigma_C)\) via well-founded recursion.
2. *(No new distinction.)* Every observation outcome is a function of \(\sigma_C\); the joint observation map factors through \(\Sigma^C\). Hence at most \(|\Sigma|^{|C|}\) supplied histories are distinguishable, and with \(|\Sigma|=2\) and \(b=|C|\), at most \(2^b\) supplied histories are distinguishable.
3. *(Role cap.)* For each event \(v\), its *role function* \(f_v:\Sigma^C\to\Sigma\), \(f_v(c)=\sigma(P_c)(v)\) (where \(P_c\) is \(P\) with support assignment \(c\)), is a function of the \(b\) supplied symbols. With \(|\Sigma|=2\), the number of distinct role functions realized anywhere in \(P\) is at most
\[
\#\{f:\{0,1\}^b\to\{0,1\}\}=2^{2^b}.
\]
4. *(Probabilistic reading.)* If the supplied support is a random variable \(H\) of entropy \(H(H)\le b\log_2|\Sigma|\), any downstream deterministic observation chain \(H\to Y_1\to\dots\to Y_k\to Z\) is a Markov chain and satisfies \(I(H;Z)\le I(H;Y_i)\) (data processing; Cover–Thomas Theorem 2.8.1); no deterministic processing increases \(H(Y)\le H(H)\). `[P]` for the deterministic form; the stated inequality is the textbook DPI cited in §3.

*Proof.* (1) Well-founded induction on \(\prec\): if all \(u\prec v\) are determined, then the finite tuple \(\sigma|_{D(v)}\) is determined and \(\sigma(v)=\rho_v(\sigma|_{D(v)})\); minimal events have their value in \(\sigma_C\). (2) Composition of deterministic maps \( \Sigma^C \to \Sigma^{\text{observed}} \). (3) A role function is a map from the \(|C|\)-symbol alphabet to \(\Sigma\); there are \(|\Sigma|^{|\Sigma|^{|C|}}\) such maps, which for \(|\Sigma|=2\) is \(2^{2^b}\). (4) Deterministic functions of \(H\) satisfy \(I(H;Y)=H(Y)\le H(H)\); composing deterministic functions gives a Markov chain, so DPI applies. \(\square\)

*Discussion.* Part 2 is an operational data-processing statement: interventions on internal events can recombine and test distinctions but cannot refine the partition of supplied histories beyond the supplied support. Part 3 is the quantitative form: even a huge, non-monotone, turnover-heavy fabric with many events can realize at most \(2^{2^b}\) distinct binary roles if its supplied support has \(b\) bits. The bound is independent of the number of local rules or how semantically elaborate the law is, because the law can only map the existing \(2^b\) inputs to outputs.

**Corollary 1.1 (Tightness on a declared basis).** On the fan-in-2 basis \(\{\text{NOT},\text{AND},\text{OR}\}\) with boundary projections and no free constants, the cap \(2^{2^b}\) is attained: every Boolean function of \(b\) supplied bits is realized by a finite event DAG. Exact minimum depths from a fixed-point closure `[L]`: \(b=1\): 4/4 functions, maximum minimum depth 2 (histogram \(0{:}1,1{:}1,2{:}2\)); \(b=2\): 16/16, maximum minimum depth 3 (histogram \(0{:}2,1{:}4,2{:}8,3{:}2\)); \(b=3\): 256/256, maximum minimum depth 5 (histogram \(0{:}3,1{:}9,2{:}40,3{:}114,4{:}88,5{:}2\)). For \(b=2\) the 16 functions split exactly: 2 constants, 4 functions factoring through one 1-bit sub-support each (2 depending non-constantly on \(x\), 2 on \(y\)), and **10** genuinely joint functions depending on both supplied bits. This is a finite model of dependence on two incomparable supplied resources, not a model of semantic joint-construction in W9-A's sense.

**Corollary 1.2 (Structural vs semantic generativity).** Fix \(b\) and any well-founded finite-interface law. The event count \(|E|\) (and causal depth) can be unbounded while role diversity stays ≤ \(2^{2^b}\). The lab's 4-event chain from one supplied bit in the \(\{\text{copy},\text{not}\}\) basis has 4 events and only 2 distinct roles (`[0,1]` and `[1,0]`) out of a cap of 4 `[L]`. Therefore:
- **Structural (syntactic) generativity** — unbounded event count, depth, turnover, arrangement — is possible from fixed support and creates no new observation-role functions. A preprogrammed tower is one such structure.
- **Semantic (distinction) generativity** — a strictly refining family of observation roles — requires at least one of: (i) growing supplied support \(|C|\) or label/observation alphabet \(\Sigma\); (ii) nondeterminism/noise that produces observable outcomes not determined by supplied data (with a declared observation/error model); (iii) abandoning well-foundedness or introducing cyclic rule dependence (the trilemma of Theorem 3). A deterministic well-founded fabric with fixed finite support cannot manufacture new semantic distinctions.

### 1.3 Theorem 2 — Repair-information factorization `[P]`

Sustained organization is often indexed by repair under damage (`DIRECTION.md`; Wave-9-J repair-requires-disjunction). The following boundary says repair cannot beat information.

**Theorem 2.** Let \(\mathcal{F}\) be a class of presentations/fabrics, \(d\) a damage map producing *surviving data* \(d(P)\) (retained history labels included if they survive), and \(\tau\) a target observation/behavior. A deterministic repair map \(R\) (producing a repaired presentation from \(d(P)\)) satisfies \(\tau(F(R(d(P))))=\tau(F(P))\) for all \(P\in\mathcal{F}\) if and only if \(\tau(F(\cdot))\) is a function of \(d(\cdot)\) on \(\mathcal{F}\), i.e.
\[
d(P)=d(Q)\ \Longrightarrow\ \tau(F(P))=\tau(F(Q)).
\]
*Proof.* (⇒) If \(d(P)=d(Q)\) then determinism gives the same repaired presentation \(R(d(P))=R(d(Q))\); its target value must equal both \(\tau(F(P))\) and \(\tau(F(Q))\), so they are equal. (⇐) Choose any representative per \(d\)-equivalence class and define \(R\) to return a presentation in that class with the class's common target; or recompute it from surviving data. \(\square\)

**Corollaries.**
- **(a) No erased-rule repair without a record.** If damage erases a local rule \(\rho_v\) and no surviving event/record depends on its former value, two fabrics differing only in \(\rho_v\) with different targets have identical surviving data; no deterministic repair using only surviving data can restore both. *Lab witness* `[L]`: nodes \(0\to1\), supplied \(0=0\); \(F_1\) has \(\rho_1=\text{NOT}(0)\) (target 1), \(F_2\) has \(\rho_1=\text{COPY}(0)\) (target 0). Surviving data are identical. Enumerating all four basis replacements \((\text{const }0,\text{const }1,\text{copy }0,\text{not }0)\) yields outcomes \((0,1,0,1)\); rules matching target 1 and rules matching target 0 exist, but **no rule matches both**, so no uniform deterministic repair exists (independent check 38/38, `no_uniform_deterministic_repair=true`).
- **(b) Label-only damage is trivially repairable.** If rules and support survive, recomputing downstream labels from the supplied support and rules (Theorem 1(a)) restores every derivable target. What looks like "self-repair" under label-only damage is recomputation from spectator support, requiring no repair-specific structure.
- **(c) Nontrivial repair needs surviving records.** To restore erased rule content, that content must be a function of surviving data — a redundant copy or retained history record. Records are part of the supporter content; redundancy costs supporter bits and is not generated from nothing. The positive control in the lab only recomputes a target already a function of the surviving supplied \(0\) (`NOT 0 = 1`). Theorem 2 is the abstract information-theoretic form behind finite replica/spare-coordinate boundaries; it does not by itself forbid nontrivial repair when histories are retained, but it requires counting those records as support.
- **(d) Stochastic qualification.** For a probabilistic error model, redundancy can correct noise, but a repair strategy's success probability is still constrained by the conditional distribution of the target given surviving data; no claim beyond the deterministic theorem is made here.

### 1.4 Theorem 3 — Spectator vacuity, presentation relativity, law trilemma `[P]`/`[B]`

**Theorem 3.**
- **(a) Vacuity.** For every completed fabric \(F=(E,\prec,\sigma)\), there is a presentation with every event supplied (\(\rho_v=\text{const }\sigma(v)\), \(C=E\)), and one supplying the full description. Hence "not supported by any spectator" is empty for an unrestricted spectator; any anti-spectator property is necessarily a comparison of **supporter classes or budgets**.
- **(b) Presentation relativity.** The same completed labelled fabric can have presentations with different supplied supports. *Exact witness* `[L]`: the completed chain \(0\to1\to2\) with labels \((0,1,0)\) is presented by \(P_1\): `const 0; not 0; not 1` with const support \(\{0\}\) (size 1), and by \(P_2\): `const 0; const 1; const 0` with const support \(\{0,1,2\}\) (size 3). Evaluation agrees (`same_completed_fabric=true`). Thus whether an event is "derived" or "supplied" is a property of the **presentation** (rule assignment and support), not of the completed causal fabric alone. No isomorphism-invariant predicate of completed labelled fabrics can separate a "constructed" from a "preprogrammed" presentation of the same completed fabric.
- **(c) Basis-relative minimal support; exact finite value.** Fix the basis \(\{\text{const},\text{copy},\text{not}\}\) (rules freely chosen per event). For any finite DAG and any labelling, every causal **source** (event with no predecessor) must be `const`; every non-source can choose `copy` or `not` from any one predecessor to match its desired label. Hence the minimum supplied support over presentations in this basis is **exactly the number of causal sources**, independent of the labelling. *Exact lab check* `[L]`/`[I]`: over all 8 edge subsets of the ordered 3-node set respecting \(0<1<2\) and all 8 labellings (64 completed labelled fabrics, 216 presentations, every topological-order evaluation identical), minimum-support counts are \(\{1{:}24,\ 2{:}32,\ 3{:}8\}\), which equals 8 labellings times the 3, 4 and 1 graphs having 1, 2 and 3 sources respectively. The completed fabric \((0,1,0)\) itself admits four distinct const supports \(\{0\},\{0,1\},\{0,2\},\{0,1,2\}\); its basis-relative minimum is 1.
- **(d) Law trilemma.** In any well-founded finite-interface fabric, Theorem 1 determines the entire completed fabric from \((C,\sigma_C,\rho)\). Therefore a regularity can fail to be "spectator-supplied" only by:
  1. **Declaring some supplied data non-spectator** — a law class \(\mathcal{L}\), boundary convention, or observation semantics is supplied and exempted by fiat;
  2. **Abandoning well-foundedness** — infinite descending causal chains with no minimal cut: then there is no finite base, and either the infinite history is supplied or an infinite uniform law generates it (still a supporter);
  3. **Cyclic rule dependence** — a rule depends on its own or a descendant's state, which is not a well-founded causal order and need not have a unique completion.
  In every case something is supplied; only *what counts as spectator* changes. Absolute spectator elimination is unobtainable.

*Proof.* (a) trivial presentation. (b) explicit evaluation of \(P_1,P_2\). (c) source necessity and copy/not suffices by topological induction. (d) case split on whether the recursion has a supplied base, is non-well-founded, or is cyclic. \(\square\)

*Reading.* Theorem 3 is the lane's sharpest boundary to the anti-spectator/constructional-dependence program: **"anti-spectator" cannot be an intrinsic property of a completed causal fabric**. The W9-A escape routes (non-effective primitives, restricted constructors, infinite-rank closure, meaningful regularity, alternative anti-spectator notions) are all, under this formulation, choices of supporter class: they relocate the spectator to the law, closure, encoding or observation interface. This does not make those routes useless — a support-relative positive witness can be non-vacuous — but every such witness must state what remains supplied, and no completed-fabric-only predicate can do the job.

---

## 2. Exact finite lab `[L]`/`[I]`/`[H]`

Directory: `experiments/computation_as_spacetime/wave10/W10_J_fresh_alternative/`.

| file | role |
|---|---|
| `w10j_lab.py` | exact stdlib enumeration: truth-table closure, 3-node presentations, presentation swap, syntactic/semantic chain, repair witness; writes `results.json` |
| `independent_check.py` | from-scratch recomputation, no import of the lab; 38 checks incl. canonical digest |
| `test_w10j.py` | 6 stdlib `unittest` tests |
| `results.json` | deterministic output; digest `e91273b2f50725119c68ca1a9cf14eee7ec2b1bb6de2515d9c4f0de39436f0aa` |
| `README.md` | lab description and limits |

Exact commands and observed results (run from the lab directory, or with full relative paths from repository root):

```bash
python3 experiments/computation_as_spacetime/wave10/W10_J_fresh_alternative/w10j_lab.py
python3 experiments/computation_as_spacetime/wave10/W10_J_fresh_alternative/independent_check.py
python3 -m unittest -v experiments/computation_as_spacetime/wave10/W10_J_fresh_alternative/test_w10j.py
```

Observed: `w10j_lab.py` exits 0; `independent_check.py` reports `checks_total=38, checks_passed=38, digest_match=true, ok=true`; `unittest` reports 6 tests OK. Re-running the lab produces the same digest. Key exact outputs: role counts/depths \(b=1,2,3\) as in Corollary 1.1; 216 presentations / 64 completed fabrics; min-support distribution \(\{1{:}24,2{:}32,3{:}8\}\); presentation swap supports 1 vs 3 for the same completed fabric; 4-event chain with 2 distinct roles; repair no-uniform-strategy with targets \(1\) and \(0\).

Checks include: canonical digest match; total functions \(2^{2^b}\); closure realizes all functions; essential-variable split \(2/4/4/10\); the presentation swap's two evaluations both \((0,1,0)\); exhaustive 3-node chain all 8 labellings; a 3-node V graph requiring two sources; min-support distribution matching source counts; repair targets differ, no rule matches both, positive control succeeds; chain role count.

---

## 3. Primary literature and prior-art check (bounded search, with exact qualification)

Search terms and alternative terminology used: data-processing inequality (Cover–Thomas), algorithmic Markov condition / algorithmic mutual information (Janzing–Schölkopf), logical depth and physical complexity (Bennett), effective complexity (Gell-Mann–Lloyd), causal emergence (Hoel–Albantakis–Tononi), no-free-lunch (Wolpert–Macready), algorithmic statistics / Kolmogorov structure function (Vereshchagin–Vitányi). Search was bounded to two `web_search` batches and four `fetch_content` batches; two fetches failed (Gell-Mann–Lloyd PDF aborted; Hoel et al. 403), so those are recorded as **snippet-only, not primary-read**.

**Primary-read sources (actual text read, with locators):**
1. **T. M. Cover and J. A. Thomas, *Elements of Information Theory*, 2nd ed. (Wiley, 2006), Theorem 2.8.1 (data-processing inequality).** Read via the `InfoTheoryLib` formalization page `https://www.nerini.org/infotheorylib/docs/InfoTheoryLib/MarkovChain/DataProcessing.html` (exact statement: if \(X\to Y\to Z\) then \(I(X;Y)\ge I(X;Z)\), equality iff \(X\to Z\to Y\); corollary \(I(X;g(Y))\le I(X;Y)\)), which cites [CT06] §2.8; and a search-result snippet locating Theorem 2.8.1 on p. 22 of a chapter-2 notes PDF (`https://samfinlayson.com/files/notes/Cover_and_Thomas_ch2_entropy.pdf#page=22`). **Qualification:** I did not read the physical textbook page directly (the PDF fetch aborted); the theorem statement is read from the formalization page, so this is a formalization-indexed textbook citation, not a direct page-image read. Used only for the probabilistic reading of Theorem 1(4).
2. **D. Janzing and B. Schölkopf, "Causal inference using the algorithmic Markov condition," arXiv:0804.3678v1 [math.ST] (23 April 2008); IEEE Trans. Inform. Theory 56(10):5168–5194 (2010), DOI 10.1109/TIT.2010.2060095.** Primary PDF `https://arxiv.org/pdf/0804.3678` pp. 1–11 read: abstract, Definition 2 (algorithmic mutual information \(I(x:y):=K(y)-K(y|x^*)\)), Definition 3 (conditional algorithmic mutual information), Lemma 3 (symmetric form \(I(x:y)\overset{+}{=}K(x)+K(y)-K(x,y)\)), and the discussion of replacing conditional stochastic independence with vanishing conditional algorithmic mutual information. Table of contents p. 2 records §4.2 "Resource-bounded complexity" p. 42 (body not read). Relevance: prior art for replacing a statistical independence/spectator condition by a declared computable complexity criterion, and for the conditional nature of such criteria (the condition is supplied); not used to claim novelty.
3. **C. H. Bennett, "Logical Depth and Physical Complexity," in R. Herken (ed.), *The Universal Turing Machine: A Half-Century Survey* (Oxford University Press, 1988), pp. 227–257.** Primary PDF `https://www.cs.ucdavis.edu/~doty/papers/LogicalDepthAndPhysicalComplexity.pdf`, abstract and §1–§2 (PDF pp. 1–12 of 33) read. Definitions/quotes: logical depth is "the time required by a standard universal Turing machine to generate it from an input that is algorithmically random"; the paper distinguishes depth from "ambitious" and "cryptic" complexity and discusses "buried redundancy"; the slow-growth law says deep objects cannot be quickly produced from shallow ones. Relevance: prior-art distinction between shallow supplied descriptions and objects carrying evidence of nontrivial causal/computational history — close in spirit to "constructional dependence" and to the structural-vs-semantic distinction; it does not provide the finite supporter-capacity/role-cap theorem here and is machine-relative/uncomputable, whereas our finite lab is exact and basis-relative.
4. **N. K. Vereshchagin and P. M. B. Vitányi, "Kolmogorov's Structure Functions and Model Selection," arXiv:cs/0204037v5 (5 August 2004), IEEE Trans. Inform. Theory.** Abstract only read at `https://arxiv.org/abs/cs/0204037`: structure function \(h_x(\alpha)=\min_{S\ni x,\,K(S)\le\alpha}\log|S|\); every graph is realized by a structure function; (un)computability of the algorithmic minimal sufficient statistic. Relevance: prior art for a *tradeoff curve* between model/supporter complexity and residual description — the closest existing analogue of our "supporter budget vs role capacity" tradeoff; we did not read the body, so no theorem-level comparison is claimed.

**Snippet-only sources (not primary-read; not load-bearing):**
- M. Gell-Mann and S. Lloyd, "Effective Complexity," Santa Fe Institute Working Paper 2003-12-068 (26 June 2003), later in *Nonextensive Entropy* (2004), pp. 387–398. Search snippets describe EC as the compressed description length of an entity's regularities, excluding random/incidental information, and note that what counts as a regularity depends on which features are considered important. Qualifies the "meaningful regularity" discussion in W10-A; not relied on for any theorem here.
- E. P. Hoel, L. Albantakis and G. Tononi, "Quantifying causal emergence shows that macro can beat micro," PNAS 110(49):19790–19795 (2013), DOI 10.1073/pnas.1314922110. Search snippet: macro effective information can exceed micro under their measure; macro still supervenes on micro. Not read in full.
- D. H. Wolpert and W. G. Macready, "No Free Lunch Theorems for Optimization," IEEE Trans. Evolutionary Computation 1(1):67–82 (1997), DOI 10.1109/4235.585893. Snippet: averaged uniformly over all problems, no algorithm dominates. Conceptual analogy only to the supporter-relative point (no prior-free performance); not used as a theorem.
- R. Landauer, "Irreversibility and Heat Generation in the Computing Process," IBM J. Res. Dev. 5(3):183–191 (1961); C. H. Bennett, "Logical Reversibility of Computation," IBM J. Res. Dev. 17(6):525–532 (1973). Snippets only; not used; the lane makes no physical/thermodynamic claim.

**Novelty qualification.** The finite results in §§1–2 are elementary counting/induction/data-processing facts in a declared finite DAG specialization. They overlap in spirit with data-processing, algorithmic-statistics/logical-depth prior art and with prior internal carrier bounds (`T1` bounded-interface bound, W9-A finite semantic ceiling). No priority or novelty claim is made; a bounded search cannot establish priority.

---

## 4. Failures, limits and hidden assumptions

- **Declared specialization, not a theory of all fabrics.** The exact lab is finite DAGs, two labels, basis \(\{\text{const},\text{copy},\text{not},\text{and},\text{or}\}\). The general theorem is stated for well-founded finite-interface causal orders; infinite-state alphabets, dense orders, and non-well-founded orders are outside the proof (the last is Theorem 3(d)).
- **Finite-interface hypothesis is load-bearing.** If \(D(v)\) may be infinite, a rule can read the whole past and the recursion/induction fails (scope boundary; matches known infinite-fabric compactness warnings in prior work; not re-proved here).
- **Determinism.** Theorems 1–2 are deterministic. For stochastic or quantum operational models, the cardinality cap should be replaced by an appropriate channel capacity/data-processing bound; only the classical DPI reading is stated, and no probabilistic/quantum role-cap theorem is proved.
- **Support counting is not Kolmogorov complexity.** Minimum const support is basis-relative and computed over freely chosen presentations; it is not a machine-independent description length. In the \(\{\text{const},\text{copy},\text{not}\}\) basis the minimum equals the number of causal sources, which is a graph invariant; changing the basis changes it. No claim about uncomputable minimal sufficient statistics is made.
- **Observation semantics supplied.** Definition 1.2 assumes the observation/intervention contexts are declared; "new distinction" is relative to them. Changing observation semantics can change the organization (as in the carrier's `Obs`-relative recovery), and this is a spectator too.
- **Repair model assumes uniform deterministic strategies from surviving data.** A repairer that knows which original fabric it is in, or that can use an external oracle, is outside Theorem 2; randomised repair has only the conditional-distribution bound stated. Retained history is counted as surviving data; if history is damaged, the boundary moves.
- **No positive anti-spectator witness.** The lane proves a boundary and gives exact finite examples; it does not construct a non-vacuous relative positive witness and does not resolve W9-A's escape routes or W10-A/B's targets.
- **Comparison is against brief descriptions only.** At authoring time `notes/computation_as_spacetime/wave10/` contained only `WAVE10_BRIEF.md` and `ORCHESTRATION_LOG.md`; no W10-A or W10-B note existed in this worktree, so §5 compares to the brief's descriptions and to the Wave-2 carrier draft and Wave-9 synthesis (read only after §§1–4).

---

## 5. Post-derivation comparison with prevailing carrier/fiber and W10-A/B proposals

*This section was written only after §§1–4 were derived. The prevailing materials consulted were `manuscript_causal_fabric.md` Draft 0.9 (grepped and read selectively), `notes/computation_as_spacetime/wave9/SYNTHESIS_WAVE9.md` (grepped/selected sections), and `WAVE10_BRIEF.md`.*

### 5.1 What the prevailing carrier/fiber says (as read)

- The recommended carrier is a layered event/configuration structure with modules \(M=(R,\partial R,\mathrm{In},\mathrm{Out})\), operational type \(\tau(M)\) under a declared intervention/observation semantics, and predicates including constructional generativity \(CG\) and unbounded accumulation \(UA\) (`manuscript_causal_fabric.md` §§2, 4.5, 5.1).
- Prior exact bounds: bounded-interface bound on strict operational types \(|\mathcal{T}|\le 2^{N_m^2}\) (T1 Thm 1); finite causal-horizon bound on supports (T1 Thm 2); no order-theoretic predicate distinguishes computational from arbitrary causal order without additional uniformity/interface/generativity structure (A1 Cor. 3.8). The preprogrammed tower W7 satisfies \(CG/UA\), so \(CG/UA\) are not anti-spectator; constructional generativity is queryable only against a declared intervention architecture (T1).
- Wave 9 (read after derivation): W9-A's semantic implementation structure and non-monotone turnover carrier, join collapse, finite semantic ceiling, \(J(T)\) bolt-on reduction, and **class-indexed obstruction** Theorem 5.3 for \(\mathcal{C}_{\mathrm{eff}}\) with finite semantic closure or a fixed finite template; five escape routes open (meaningful regularity; infinite-rank semantic closure; restricted constructor/encoding; non-effective/unbounded primitives; alternative anti-spectator notion); no positive anti-spectator witness. W9-J independently: support-level invisibility, joint conjunctive requirement monotone-realizable, repair-requires-disjunction, finite valuation bound. W8-A: checksum/padding closure and replica/spare-coordinate repair boundaries.

### 5.2 What survives

1. **Class-indexed no-go/boundary form.** My Theorem 1's role cap \(2^{2^b}\) is reached from a different primitive (supplied-support information capacity plus data processing) than the carrier's semantic-closure ceiling; it converges with the spirit of T1's bounded-interface bound \(|\mathcal{T}|\le 2^{N_m^2}\) and W9-A's finite semantic ceiling, and does not overturn them. It survives as an independent, simpler information-theoretic ceiling: **a deterministic well-founded fabric with \(b\) supplied bits cannot carry more than \(2^{2^b}\) binary roles, regardless of law size, turnover, repair or semantic elaboration.**
2. **Preprogrammed tower / structural growth.** Corollary 1.2 explains exactly why W7-style towers satisfy structural generativity \(CG/UA\): event count/depth unbounded from fixed support with bounded role set. Any criterion that reads unbounded structure as semantic novelty is defeated; only a role/distinction-refinement clause can distinguish. This is consistent with W9-A's finding that \(CG\) is not anti-spectator.
3. **Support/presentation invisibility.** W9-J's support-level invisibility and W8-A's representation-relative findings survive; Theorem 3(b) is a general presentation argument that applies to *any* completed-fabric-only predicate, not just support-level semantics: same completed labelled fabric, opposite "derived vs supplied" presentations. This strengthens the case that anti-spectator must be presentation/supporter-relative.
4. **Repair boundaries.** W8-A's spare-coordinate/replica no-go and W9-J's repair-requires-disjunction survive; Theorem 2 is their abstract information-theoretic form: a uniform deterministic repair strategy exists iff the target factors through surviving data. It adds a general statement (no uniform repair across histories with identical surviving data) and explains why retained records/history count as spectator-supplied support.
5. **"State what remains supplied."** The program's repeated demand to declare encoding/observation/cost class is not a stylistic caveat under this formulation; Theorem 3 shows it is unavoidable: every anti-spectator claim names a supporter class.

### 5.3 What changes or is newly constrained

1. **Absolute anti-spectator is vacuous; only supporter-relative questions are non-empty.** Theorem 3(a),(d): every fabric has a supporter (boundary + law); the W9-A/W10-B escape route "non-effective or unbounded primitives" is not an escape from spectators but the generic case. The formulation shifts the target from "can organization be produced without a spectator?" to "for declared supporter class/budget \((\mathcal{L},\text{budget})\), what organization is achievable and with what records?" This is a reframing of the W9-A escape-route list, not a resolution of any positive target.
2. **Infinite-rank semantic closure (W9-A/W10-B route 2) requires unbounded supplied/observable support.** By Corollary 1.1, if supplied support and observation alphabet stay finite, role diversity is capped at \(2^{2^b}\) regardless of how large or infinite the semantic closure is (the closure can produce only functions of the \(b\) supplied bits). If the observation alphabet or the supplied interface grows without bound, the "new distinctions" enter through that unbounded interface, which is itself supporter content. Thus W10-B's infinite-rank route can at best produce a **relative** witness where the declared interface is unbounded (or where the law class is restricted so that the infinite closure counts as non-spectator); it cannot be an absolute anti-spectator witness under Theorem 3.
3. **Meaningful regularity (W10-A route 1) is conditional on its type/supplied specifier.** A design/constructibility/conditional-complexity predicate's condition — the type, specifier, or admissible encoding — is the spectator. W8-A's checksum/padding closure (as recorded in the Wave-9 synthesis) shows that a class closed under computable tuple extension admits padding; the present formulation adds that the same conditional nature is unavoidable at the level of supporter classes. W10-A can at most define a regularity relative to a declared type and bound; it should state explicitly which part of the type/bound/shared checksum is exempted from supporter count, otherwise the preprogrammed tower/attachment attack returns.
4. **Non-monotone turnover/repair alone cannot supply semantic novelty or nontrivial repair.** Corollary 1.2 and Theorem 2: turnover of events, live-token oscillation, and bounded repair can all occur inside the \(2^{2^b}\) role cap; repair of erased rules requires surviving records counted as support. So a W10-A package satisfying persistence + bounded repair + non-monotone turnover + joint construction is still compatible with a small supporter class unless it also forces unbounded supplied role capacity or unbounded observation interface. This sharpens (but does not refute) the W10-A target: the missing clause is a supporter-budget/interface-growth clause, not another turnover gadget.
5. **Restricted constructors (W9-A route 3 / W10-B) are a legitimate relative move, but the exclusion is then class-relative.** Forbidding per-stage gadget attachment is a restriction on the law/presentation class; Theorem 3(c) shows the basis-relative minimum support is real (in the finite \(\{\text{const},\text{copy},\text{not}\}\) case, exactly the number of causal sources), so a restricted class can have a meaningful minimal-supporter invariant. But the restriction itself must be justified, and the admitted basis/encoding counts as supplied. This tells W10-B what a positive restricted-constructor witness must exhibit: a declared class with a minimal-support measure, an organization exceeding what any smaller-support member realizes, and a proof that the measure is not a renaming of the class declaration.
6. **W10-A/B proposals compared only from the brief.** Since no W10-A/B note existed here, the above are constraints/predictions for those lanes rather than comparisons to achieved claims. In particular: W10-A's meaningful-regularity condition will fail to exclude an absolute spectator (by Theorem 3) but could succeed as a relative criterion if it names its type class and counts all surviving records; W10-B's infinite-rank/restricted-constructor/infinite-closure witnesses should be expected to be relative to a declared supporter class, with the declared class doing the exclusion work.

### 5.4 Does anything in §§1–4 threaten the prevailing formulation?

No. The role cap is weaker/independent relative to the carrier's semantic ceiling and T1's interface bounds; the presentation-relativity result supports, rather than contradicts, the recorded findings that constructional generativity is architecture/observer-relative and that support-level semantics is insufficient. The main change is a **clarification and a redirection**:

> The anti-spectator/constructional-dependence program cannot be formulated as an absolute predicate of completed causal fabrics. Its non-vacuous form is a comparison of declared supporter classes/budgets \((\mathcal{L},b)\): what role/distinction diversity, repair capacity, and accumulation can a fabric realize from that support, and what records must survive damage? For deterministic well-founded finite-interface fabrics with \(b\) binary supplied bits, role diversity is capped at \(2^{2^b}\) (tight on a fan-in-2 basis), structural growth is free but semantic novelty is not, repair requires surviving records, and the completed fabric cannot distinguish its "constructed" from its "supplied" presentations.

---

## 6. Unresolved items `[O]`

- **O-W10J-1.** Find a basis-robust supporter measure (e.g. conditional/Kolmogorov complexity relative to a declared law class, or a finite-window operational analogue) that keeps the tradeoff content of Theorem 1 without the basis-relativity of minimum const support. Vereshchagin–Vitányi's structure function and Bennett's logical depth are the closest prior-art directions; body-level comparison not yet done.
- **O-W10J-2.** Formalise *accessibility*: the present model treats all supporter data as externally supplied, not as accessed by an embedded observer. Whether observer-inaccessible supporters can be meaningfully separated from supplied history (and how this interacts with the event-history retention rule) is open.
- **O-W10J-3.** Non-well-founded causal orders and infinite-support boundary notions (tail/cut supporters, limit laws). Whether a uniform infinite regress can be a non-vacuous relative anti-spectator supporter in a useful declared class is open.
- **O-W10J-4.** Replace the finite binary cap by a sharp operational capacity for probabilistic and quantum operational models (channel capacity, no-cloning/DPI analogues), and test whether a W10-A/B candidate in such a model escapes or respects the analogous bound. No claim is made here.
- **O-W10J-5.** Compare concretely with W10-A and W10-B once those lane notes exist; in particular whether a relative meaningful-regularity or restricted-constructor witness can satisfy the supporter-budget criteria of §5.3(3)–(5), and whether the W9-A escape routes reduce to supporter-class changes as predicted.

---

## 7. Files, provenance and commands

**New files (only Wave-10 lane-J outputs; no prior files edited; no commit):**
- `notes/computation_as_spacetime/wave10/W10-J_fresh_alternative.md` (this note)
- `experiments/computation_as_spacetime/wave10/W10_J_fresh_alternative/w10j_lab.py`
- `experiments/computation_as_spacetime/wave10/W10_J_fresh_alternative/independent_check.py`
- `experiments/computation_as_spacetime/wave10/W10_J_fresh_alternative/test_w10j.py`
- `experiments/computation_as_spacetime/wave10/W10_J_fresh_alternative/results.json`
- `experiments/computation_as_spacetime/wave10/W10_J_fresh_alternative/README.md`

**Exact commands run (repository root or lab directory; outputs as above):**
```bash
python3 experiments/computation_as_spacetime/wave10/W10_J_fresh_alternative/w10j_lab.py
python3 experiments/computation_as_spacetime/wave10/W10_J_fresh_alternative/independent_check.py
python3 -m unittest -v experiments/computation_as_spacetime/wave10/W10_J_fresh_alternative/test_w10j.py
```

**Readback evidence:** `results.json` canonical digest `e91273b2f50725119c68ca1a9cf14eee7ec2b1bb6de2515d9c4f0de39436f0aa`, stable across reruns; independent check 38/38 checks passed; unittest 6/6 passed; lab enumerates 216 presentations / 64 completed labelled fabrics on 3 nodes; role counts 4, 16, 256 with max minimum depths 2, 3, 5 for \(b=1,2,3\).

**Timebox note.** Lane finished under a hard ~20-minute budget; the bounded search/readback could not retrieve full texts for Gell-Mann–Lloyd and Hoel–Albantakis–Tononi (recorded as snippet-only), and no W10-A/B notes existed in this worktree at authoring time. The overall computation-as-spacetime program is not completed; this lane is a boundary and reformulation result, not a resolution of organized generativity or emergent geometry.
