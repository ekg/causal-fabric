# Prior art: tensor geometry, matroids/entropy, algebraic models, cellular automata, causal sets

Status: inaugural prior-art memo (research lane `prior_art/tensor_geometry_ca.md`).
Owner: `nstc-researcher`.
Scope: primary-source survey for the Necessary Spacetime of Computation (NSTC) program. Focus: (1) tensor networks, factorization, rank and asymptotic spectra; (2) matroids, polymatroids and entropy regions; (3) algebraic geometry of models; (4) cellular-automata classification/equivalence; (5) causal sets and emergent-spacetime analogies where mathematically relevant.

Method note: citations below were checked against publisher/arXiv/DOI records and, for selected items, the full text or HTML version. Theorem numbers are given where the source labels them; otherwise the section is identified. "Established" means a theorem in the cited mathematical literature; "conditional physics analogy" means a result under physics/model hypotheses that are not a general theory of computational spacetime. Two exact arithmetic checks on the Vámos rank function were run locally (see §2.4 and §8).

## 0. Executive synthesis for NSTC

1. **Static tensor descriptions lose causal orientation.** Graphical models and tensor networks are dual under hypergraph duality (Robeva–Seigal 2019), and tensor networks are polynomial images of parameter spaces whose images need not be closed (Landsberg–Qi–Ye 2012; Barthel–Lu–Friesecke 2022). A contraction graph encodes factorization, not temporal order. Treating a tensor network as a "geometry" silently supplies a factorization/contraction convention, not a causal process.
2. **Rank is not a compositional scalar.** Exact tensor rank is NP-hard (Håstad 1990; Hillar–Lim 2013), rank sets are not closed for order ≥ 3 (de Silva–Lim 2008), and rank is not multiplicative under the ordinary tensor product (Christandl–Jensen–Zuiddam 2018). Asymptotic spectra (Strassen 1988; modern formulation in Wigderson–Zuiddam 2025/2026) give a rigorous duality theory, but even there the single-letter spectral points are only bounds unless equality theorems apply. **NSTC implication:** any "cost" or "information" invariant for causal resources must be tested for sub/super-multiplicativity, closure, and single-letter vs multi-letter gaps.
3. **Shannon/polymatroid data are not enough for n ≥ 4.** The closure of the entropy region equals the Shannon cone for n ≤ 3, but is strictly smaller and non-polyhedral for n ≥ 4 (Zhang–Yeung 1998; Matúš 2007). Ingleton's inequality and linear-rank inequalities apply to linear/representable structures, not arbitrary entropies; the Vámos matroid violates both Ingleton and Zhang–Yeung (exact check in §2.4). **NSTC implication:** necessary submodularity/mutual-information inequalities do not characterize realizable joint-information structures; exact realizability questions can require infinite non-Shannon families, and matroid representability is only a special linear model.
4. **Algebraic model geometry separates generic from global and exact from limiting.** Parameterized statistical/tensor models have dimensions, defects, singularities, and boundary points; generic identifiability is weaker than global identifiability and is parameterization-dependent (Allman–Matias–Rhodes 2009). Semialgebraic models have finitely many connected components/cell decompositions (Bochnak–Coste–Roy 1998; van den Dries 1998), but this is a finiteness statement, not an effective classification.
5. **Cellular-automaton classification is not algorithmically total.** In 1D, injectivity/surjectivity are decidable (Amoroso–Patt 1972), but nilpotency (Kari 1992) and conjugacy of one-sided CA (Jalonen–Kari 2018/2020) are undecidable; in 2D, reversibility and surjectivity are undecidable (Kari 1990, 1994); topological entropy is uncomputable (Hurd–Kari–Culik 1992); formal Wolfram/Culik–Yu classes are undecidable (Culik–Yu 1988). Standard CA also assumes a homogeneous group action and a global synchronous update; asynchronous schedules change the dynamics (Fatès 2014). **NSTC implication:** classify relative to an explicit observational/equivalence notion, not "all rules"; do not assume synchronous global ticks or lattice translation invariance.
6. **Causal-set geometry is a conditional continuum correspondence, not an automatic derivation.** Locally finite posets encode order; volume comes from element counting; dimension estimators (Myrheim–Meyer) are statistical continuum limits. In Lorentzian geometry, causal order determines conformal structure under distinguishing hypotheses (Malament 1977; Hawking–King–McCarthy 1976), but not scale. Holographic/MERA/entanglement "emergent geometry" claims are conditional physics analogies, not theorems about computational realization.

---

## 1. Tensor networks, factorization, rank, and asymptotic spectra

### 1.1 Factorizations and static invariants (established)

- **CP (CANDECOMP/PARAFAC) and Tucker.** Kolda–Bader give the standard survey: CP writes a tensor as a sum of rank-one tensors; Tucker uses a core tensor plus mode matrices; higher-order SVD gives multilinear ranks. Unlike matrices, CP rank can exceed mode dimensions and best low-rank approximations need not exist. (Kolda & Bader, *SIAM Rev.* 51(3):455–500, 2009, DOI 10.1137/07070111X; PDF: http://kolda.net/publication/TensorReview.pdf)
- **Tensor train / matrix product states.** Tensor-train (TT) ranks are ranks of unfolding matrices; every tensor has an exact TT representation with bounded ranks (Oseledets, *SIAM J. Sci. Comput.* 33(5):2295–2317, 2011, DOI 10.1137/090752286). Hierarchical tensor formats and their approximation theory are developed in Hackbusch, *Tensor Spaces and Numerical Tensor Calculus* (Springer, 2012, DOI 10.1007/978-3-642-28027-6).
- **Tensor rank hardness.** Håstad proved tensor rank NP-complete over finite fields (and NP-hard over the rationals) for order-3 tensors: *J. Algorithms* 11(4):644–654 (1990), DOI 10.1016/0196-6774(90)90014-6. Hillar–Lim extended NP-hardness to many multilinear numerical-linear-algebra problems, including deciding 3-tensor rank and best rank-1 approximation, eigenvalues/singular values/spectral norm, and nonnegative definiteness of symmetric 4-tensors (with symmetric restrictions retained): *J. ACM* 60(6), Art. 45 (2013), DOI 10.1145/2512329; arXiv:0911.1393v5.
- **Border rank and non-closed rank sets.** For order ≥ 3, the set of rank-≤r tensors need not be closed; the closure is the border-rank-≤r variety. A rank-3 $(2,2,2)$ tensor can be a limit of rank-2 tensors, so the best rank-2 approximation problem can have no minimizer (de Silva & Lim, *SIAM J. Matrix Anal. Appl.* 30(3):1084–1127, 2008, DOI 10.1137/06066518X; arXiv:math/0607647).
- **Secant-variety formulation.** The cone over the r-th secant variety of the Segre variety is the border-rank-≤r locus. Abo–Ottaviani–Peterson give an induction method and classify defective cases for r < 7 (*Trans. Amer. Math. Soc.* 361:767–792, 2009; arXiv:math/0607191). Landsberg–Manivel study ideals of secant varieties, including generators of the first secant ideal for three factors and set-theoretic equations for any number of factors (*Found. Comput. Math.* 4:397–422, 2004; arXiv:math/0311388). Landsberg's *Geometry and Complexity Theory* (Cambridge Studies in Advanced Mathematics 169, 2017) places these in the algebraic-complexity setting.

### 1.2 Exact rank is not multiplicative; asymptotic spectra (established)

- **Asymptotic spectrum and duality (Strassen).** Strassen associates to a semiring of tensors a compact Hausdorff space of spectral points (monotone under restriction, additive under direct sum, multiplicative under tensor product, normalized). The asymptotic preorder is characterized by pointwise order of all spectral points; asymptotic rank is the maximum over the spectrum and asymptotic subrank is the minimum under the relevant hypotheses. Original: V. Strassen, "The asymptotic spectrum of tensors", *J. Reine Angew. Math.* 384:102–152 (1988), DOI 10.1515/crll.1988.384.102. Modern statement with explicit theorem labels: Wigderson–Zuiddam, "Asymptotic spectra: Theory, applications and extensions", *Bull. Amer. Math. Soc.* 63(2):199–331 (2026; manuscript PDF dated 2025), DOI 10.1090/bull/1880, Theorem 3.22 (asymptotic preorder duality), Theorem 3.25 (asymptotic rank = sup spectral points), Theorem 3.26 (subrank as infimum, with a gapped condition for equality).
- **Universal spectral points and quantum functionals.** Christandl–Vrana–Zuiddam construct the first nontrivial universal spectral points over $\mathbb C$: $F_\theta(t)=2^{E_\theta(t)}$, where $E_\theta(t)=\sup_{g_i}\sum_i\theta(i)H(\operatorname{Tr}_i((g_1,\dots,g_k)\cdot t))$, $H$ is von Neumann entropy, and $\theta$ is a probability distribution on tensor legs. The gauge points are universal spectral points from Strassen (1988, Eq. 3.10). The paper also connects the asymptotic spectrum to the quantum marginal problem/entanglement polytope and characterizes asymptotic slice rank. (Christandl, Vrana & Zuiddam, *J. Amer. Math. Soc.* 36(1):31–79, 2023, DOI 10.1090/jams/996; arXiv:1709.07851v3, Theorem 1.1 and §1.)
- **Nonmultiplicativity of tensor rank.** Christandl–Jensen–Zuiddam prove that if a tensor has border rank strictly less than rank, then its rank is not multiplicative under a sufficiently high **ordinary tensor product** (concatenating legs). Example: the 3-qubit W tensor satisfies $R(W_3^{\otimes2})\le 8<9=R(W_3)^2$ (arXiv:1705.09379v4, main theorem and Example 2; Props. 13, 14, 17, 18). Published in *Linear Algebra Appl.* 543:125–139 (2018), DOI 10.1016/j.laa.2017.12.020.
  - **Critical caveat:** this is not the same product as the **tensor Kronecker product** used in algebraic complexity (grouping corresponding legs to keep tensor order fixed). Nonmultiplicativity under the Kronecker product was already known from Strassen; the paper explicitly separates the two. They leave open whether border rank and asymptotic rank are multiplicative under the ordinary tensor product. Lower bounds on border rank from generalized/Young flattenings do multiply.
- **Graph extension.** Zuiddam characterizes Shannon capacity as a minimum over the asymptotic spectrum of graphs, extending the same duality template beyond tensors (*Combinatorica* 39(5):1173–1184, 2019, DOI 10.1007/s00493-019-3992-5; arXiv:1807.00169).

### 1.3 Tensor networks: closure, dimension, contraction, area laws (established)

- **Definition and non-closure.** Landsberg–Qi–Ye define $TNS(\Gamma,\vec e,\mathbf V)$ by assigning a tensor to each vertex and contracting edge spaces. They prove:
  - (Theorem 1.3.2 / Theorem 3.0.1) $TNS(\Gamma,\vec e,\mathbf V)$ is **not Zariski closed** for any graph $\Gamma$ containing a cycle whose vertices have non-subcritical dimensions (critical or supercritical).
  - (Proposition 2.0.1) For a critical triangle with $v_1=e_2e_3$, $v_2=e_3e_1$, $v_3=e_2e_1$, the TNS is precisely the matrix-multiplication operator and its degenerations, with dimension $e_2^2e_3^2+e_2^2e_1^2+e_3^2e_1^2-(e_2^2+e_3^2+e_1^2-1)$; this connects Grasedyck's Zariski-closure question to geometric complexity theory.
  - Trees are closed (as noted in the introduction, attributed to Grasedyck).
  (Landsberg, Qi & Ye, *Quantum Inf. Comput.* 12(3–4):346–354, 2012, DOI 10.26421/QIC12.3-4-12; arXiv:1105.4449.)
- **Sharper closedness classification.** Barthel–Lu–Friesecke show: open-boundary MPS, tree tensor network states (TTNS), and MERA state sets are always closed; translation-invariant MPS with periodic boundary conditions, heterogeneous PBC MPS, and PEPS are generally not closed (explicit W-state and two-domain-state examples). (Lett. Math. Phys. 112:72, 2022, DOI 10.1007/s11005-022-01552-z; arXiv:2108.00031v2.)
- **Dimension of tensor-network varieties.** Bernardi–De Lazzari–Gesmundo determine an upper bound on the dimension of the tensor-network variety attached to a graph with bond dimensions, refine it for MPS and PEPS, and identify a "supercritical range" where the upper bound is sharp. (*Commun. Contemp. Math.* 25(10):2250059, 2023; online 2022; DOI 10.1142/S0219199722500596; arXiv:2101.03148v2.)
- **Contraction complexity.** Preparing PEPS can solve PP problems; classically simulating PEPS and contracting general tensor networks are #P-complete (Schuch, Wolf, Verstraete & Cirac, *Phys. Rev. Lett.* 98:140506, 2007, DOI 10.1103/PhysRevLett.98.140506; arXiv:quant-ph/0611050v2).
- **Area-law bounds inherent in the ansatz.** In an MPS/PEPS with virtual bond dimension $D$, a region cut by $|\partial A|$ virtual bonds has Schmidt rank at most $D^{|\partial A|}$, hence $S(A)\le |\partial A|\log D$ (for an open-boundary 1D block, two cut bonds give $S\le 2\log D$). This is a linear-algebra bound for the ansatz, not a derivation of ground-state area laws. Reviews: Verstraete–Murg–Cirac, *Adv. Phys.* 57(2):143–224 (2008), DOI 10.1080/14789940801912366, arXiv:0907.2796; Eisert–Cramer–Plenio, *Rev. Mod. Phys.* 82:277 (2010), DOI 10.1103/RevModPhys.82.277, arXiv:0808.3733; Vidal's MERA, *Phys. Rev. Lett.* 101:110501 (2008), DOI 10.1103/PhysRevLett.101.110501, arXiv:quant-ph/0610099.
  - **Caveat:** an area law for entanglement does not imply an efficient tensor-network description; there are area-law states not efficiently representable by PEPS/MERA (Ge & Eisert, *New J. Phys.* 18:083026, 2016, DOI 10.1088/1367-2630/18/8/083026; arXiv:1411.2995).
- **Algebraic geometry of MPS.** Critch–Morton give polynomial equations characterizing translation-invariant MPS and their limits, connect MPS to hidden Markov models via trace varieties/trace algebras, and state four conjectures on parameter identifiability (*SIGMA* 10:095, 2014, DOI 10.3842/SIGMA.2014.095; arXiv:1210.2812v4).

### 1.4 Tensor-network "geometry" as conditional physics analogy

Evenbly–Vidal argue that MPS/PEPS reflect the physical lattice geometry while MERA carries an emergent one-higher-dimensional "holographic" geometry related to correlation decay and entanglement scaling ("Tensor network states and geometry", *J. Stat. Phys.* 145:891–918, 2011; arXiv:1106.1082). This is a physics interpretation of particular ansätze, not a mathematical theorem that a tensor network determines a spatial manifold. The holographic literature listed in §5.4 is likewise conditional on AdS/CFT or random-tensor/quantum-state frameworks.

---

## 2. Matroids, polymatroids, and entropy regions

### 2.1 Definitions and hierarchy (established)

- **Matroid.** A matroid $(E,\mathcal I)$ is a hereditary independence system with the augmentation axiom; its rank function $r:2^E\to\mathbb Z_{\ge0}$ satisfies $r(\varnothing)=0$, $r(A)\le |A|$, monotonicity, and submodularity $r(A)+r(B)\ge r(A\cup B)+r(A\cap B)$. (Oxley, *Matroid Theory*, 2nd ed., Oxford Graduate Texts in Mathematics 21, 2011, DOI 10.1093/acprof:oso/9780198566946.001.0001.)
- **Polymatroid.** A polymatroid rank function is a normalized monotone submodular $f:2^E\to\mathbb R_{\ge0}$. Edmonds introduced polymatroids and integral polymatroids in the context of matroid polyhedra and greedy algorithms ("Submodular functions, matroids, and certain polyhedra", 1970, pp. 69–87). The associated polyhedron is $P(f)=\{x\in\mathbb R_{\ge0}^E:x(S)\le f(S)\ \forall S\}$; integer-valued submodular functions are integral polymatroids. Lovász showed a set function is submodular iff its Lovász extension is convex ("Submodular functions and convexity", 1983, pp. 235–257); standard reference: Fujishige, *Submodular Functions and Optimization*, 2nd ed., Annals of Discrete Mathematics 58, Elsevier (2005).
- **Entropy as a polymatroid.** For jointly distributed discrete $X_1,\dots,X_n$, $H(X_S)$ is normalized, monotone, and submodular, hence an **entropic polymatroid**. The set of all entropic functions is the entropy region $\Gamma_n^*$; its closure $\overline{\Gamma_n^*}$ is the **almost-entropic cone**. The Shannon cone $\Gamma_n$ is the polymatroid cone defined by the basic Shannon inequalities; it is polyhedral (finitely generated by monotonicity and submodularity/elemental inequalities). References: Shannon, "The lattice theory of information", *IRE Trans. Inf. Theory* 1(1):105–107 (1953); Yeung, "A new outlook on Shannon's information measures", *IEEE Trans. Inf. Theory* 37(3):466–474 (1991), DOI 10.1109/18.79902; Yeung, *Information Theory and Network Coding*, Springer (2008), DOI 10.1007/978-0-387-79234-7.
- **Cone convexity.** $\overline{\Gamma_n^*}$ is a closed convex cone (Matúš, "Two constructions on limits of entropy functions", *IEEE Trans. Inf. Theory* 53(1):320–330, 2007, DOI 10.1109/TIT.2006.887090).
- **n ≤ 3 vs n ≥ 4.** Zhang–Yeung record that $\overline{\Gamma_n^*}=\Gamma_n$ for n=2,3 (their previous work), and prove that $\overline{\Gamma_n^*}\subsetneq\Gamma_n$ for all n>3 via a new four-variable inequality ("On characterization of entropy function via information inequalities", *IEEE Trans. Inf. Theory* 44(4):1440–1452, 1998, DOI 10.1109/18.681320, Theorem 1 and Theorem 3). The exact (non-closed) entropy region need not fill its closure on the boundary. A conditional non-Shannon inequality was proved earlier: Zhang & Yeung, *IEEE Trans. Inf. Theory* 43 (1997), DOI 10.1109/18.641561.
- **Zhang–Yeung inequality (Theorem 3 form).** For four discrete random variables $A,B,C,D$:
  \[
  2I(C;D)\le I(A;B)+I(A;C,D)+3I(C;D\mid A)+I(C;D\mid B).
  \]
  This is valid for all entropy functions (and hence all almost-entropic vectors by continuity). (Zhang & Yeung 1998, Theorem 3; see also the transcription/check at https://github.com/cboone/zhang-yeung-inequality/blob/main/references/transcriptions/zhangyeung1998.md.)
- **Infinitely many inequalities; non-polyhedrality.** Matúš constructs infinite families of linear information inequalities for four variables and proves that $\overline{\Gamma_n^*}$ is non-polyhedral for $n\ge4$; hence no finite set of linear inequalities characterizes the almost-entropic cone in those dimensions ("Infinitely many information inequalities", *IEEE ISIT* 2007, pp. 41–44, DOI 10.1109/ISIT.2007.4557201). Dougherty–Freiling–Zeger derive the Zhang–Yeung inequality from a single auxiliary variable, give many further four-variable inequalities and infinite families, and apply them to the Vámos network (*Non-Shannon Information Inequalities in Four Random Variables*, arXiv:1104.3602v1, 2011).
- **Kolmogorov complexity analogue.** For linear information inequalities, validity for Shannon entropies is equivalent to validity for Kolmogorov complexities (up to the standard additive $O(\log n)$ accuracy/definitional conventions): Hammer, Romashchenko, Shen & Vereshchagin, *J. Comput. Syst. Sci.* 60(2):442–464 (2000). This is a correspondence about linear inequalities, not an identification of the two resource theories.

### 2.2 Linear rank inequalities, Ingleton, and representability (established)

- **Ingleton inequality.** If a matroid is representable over a field, then for all subsets $A,B,C,D$:
  \[
  r(AB)+r(AC)+r(AD)+r(BC)+r(BD)
  \ge r(A)+r(B)+r(CD)+r(ABC)+r(ABD).
  \]
  (A. W. Ingleton, "Conditions for representability and transversality of matroids", in *Théorie des matroïdes* (Brest, 1970), Lecture Notes in Mathematics 211, Springer, 1971, pp. 62–66.) It is necessary, not sufficient, for representability.
- **Ingleton is not a universal entropy inequality.** It holds for linear rank functions (representable matroids/vector-space ranks), but can fail for general Shannon entropies; Hammer et al. (2000) explicitly note the boundary between rank inequalities and Shannon entropy. Linear rank inequalities for representable matroids/linear codes are a distinct family from entropic inequalities; Dougherty–Freiling–Zeger study characteristic-dependent linear rank inequalities and network-coding rate regions (e.g., arXiv:1311.4601; "Networks, matroids, and non-Shannon information inequalities").
- **Network coding and matroids.** Scalar-linear network codes correspond to matroid representations over the base field; entropy vectors obey all information inequalities and need not have matroidal/linear structure. Vámos-network examples separate Shannon-type bounds from non-Shannon bounds. (Dougherty–Freiling–Zeger, 2011 arXiv:1104.3602; Li–Yeung–Cai, "Linear network coding", *IEEE Trans. Inf. Theory* 49(2):371–381, 2003, DOI 10.1109/TIT.2002.807289 for the linear multicast sufficiency result.)
- **Group-characterizable entropies.** Chan–Yeung establish a one-to-one correspondence between information inequalities and group inequalities (*IEEE Trans. Inf. Theory* 48(7):1992–1995, 2002, DOI 10.1109/TIT.2002.1013138). This is a proof correspondence; it does not make every entropy vector a group-characterizable vector or eliminate non-Shannon inequalities.

### 2.3 Matroids, representability, and entropic polymatroids: scope caveats

- A matroid rank function is a polymatroid function, but a general polymatroid need not be entropic and an entropic polymatroid need not be integer/matroidal. "Entropic matroid" statements must specify scaling/units (entropy in bits vs rank) and whether the rank function itself or a positive multiple is realized as an entropy vector.
- The Vámos matroid $V_8$ (rank 4 on $\{1,\dots,8\}$; nonbases $\{1234,1256,3456,3478,5678\}$) is not representable over any field (Oxley, *Matroid Theory*, Example 2.1.22 / Ch. 6; see also Wikipedia summary with references). Its rank function violates Ingleton (exact check below) and also violates the non-Shannon Zhang–Yeung inequality, so it is **not almost entropic**; the non-entropicity conclusion uses Zhang–Yeung, not Ingleton alone.

### 2.4 Exact replayable check on the Vámos rank function (local computation)

Let $r_{V_8}$ be the rank function above: $r(S)=|S|$ for $|S|\le3$; $r(S)=3$ if $|S|=4$ and $S$ is one of the five nonbases; $r(S)=4$ otherwise.

- **Ingleton violation** with $A=\{3,4\}, B=\{5,6\}, C=\{1,2\}, D=\{7,8\}$:
  \[
  \text{LHS}=15 < 16=\text{RHS}.
  \]
  This confirms non-representability (Ingleton necessary condition), but by itself does not establish non-entropicity.
- **Zhang–Yeung violation** with $A=\{1,2\}, B=\{7,8\}, C=\{3,4\}, D=\{5,6\}$:
  \[
  2I(C;D)=2,\qquad I(A;B)+I(A;C,D)+3I(C;D\mid A)+I(C;D\mid B)=0+1+0+0=1,
  \]
  so $2\le1$ fails. Because Zhang–Yeung holds for every entropy vector and its closure, $r_{V_8}$ is not almost entropic.
- Reproducibility: a short Python script using exact integer arithmetic evaluated both expressions (`python3`, see §8). This check is independent of the cited prose and matches the statement in Matúš's expository material that Vámos violates Zhang–Yeung; the exact values 15<16 and 2>1 are local calculations, not quotations.

---

## 3. Algebraic geometry of models

### 3.1 Parameterized models: varieties and semialgebraic sets (established framework)

- A finite-sample statistical model with parameter space $\Theta\subseteq\mathbb R^p$ and map $\theta\mapsto p_\theta\in\Delta_{m-1}$ is, when coordinates are polynomial/rational, the (semi)algebraic image of $\Theta$; its Zariski closure is a model variety, while probability constraints $p_i\ge0$ make the operational object semialgebraic. Standard references: Lauritzen, *Graphical Models* (Oxford, 1996); Drton, Sturmfels & Sullivant, *Lectures on Algebraic Statistics* (Birkhäuser, 2009), DOI 10.1007/978-3-7643-8905-5; Sullivant, *Algebraic Statistics* (AMS GSM 194, 2018), DOI 10.1090/gsm/194. Log-linear/hierarchical discrete models yield toric varieties and Markov bases; Gaussian graphical models yield determinantal/rank constraints.
- **Finiteness properties.** Every semialgebraic set has finitely many connected components, each semialgebraic; semialgebraic sets admit finite cell decompositions (Bochnak, Coste & Roy, *Real Algebraic Geometry*, Springer 1998, DOI 10.1007/978-3-662-03718-8, e.g. Theorem 2.4.5 per secondary citation; van den Dries, *Tame Topology and O-minimal Structures*, CUP 1998, Ch. 3). This is a structural finiteness result, not an algorithmic classification of models; cylindrical algebraic decomposition can be doubly exponential.
- **Parameters vs behavior.** Model dimension can drop on special parameter loci (defectiveness/singularities). Expected dimension = parameter count minus gauge/symmetry dimension only generically. For tensor-network varieties, Bernardi–De Lazzari–Gesmundo's upper bound is sharp only in a supercritical range, illustrating that naive parameter counting is not generally exact (arXiv:2101.03148v2).
- **Identifiability.** A parameterization is globally identifiable if the map is injective on the admissible parameter space; generically identifiable if injective off a proper algebraic/measure-zero subset. Generic identifiability is weaker and depends on the model class and parameterization; label swapping and gauge symmetries are inherent. Allman–Matias–Rhodes develop algebraic/Kruskal methods for generic identifiability in latent-structure models (*Ann. Statist.* 37(6A):3099–3132, 2009, DOI 10.1214/09-AOS689; arXiv:0809.5032). Critch–Morton give MPS--HMM trace-variety parameterizations and leave several MPS identifiability questions as conjectures (SIGMA 10:095, 2014).

### 3.2 Tensor-network geometry and graphical-model duality (established)

- **Duality of graphical models and tensor networks.** Robeva–Seigal show that a discrete graphical model on a hypergraph $H$ corresponds to a tensor hypernetwork on the dual hypergraph $H^*$ (Theorem 2.1; Corollary 2.1), with marginalization dual to contraction (Proposition 3.4), and belief propagation corresponding to a tensor-network contraction algorithm. Nonnegativity of potentials restricts to the probabilistic case; over $\mathbb C$ one obtains the algebraic tensor-network object. (*Information and Inference* 8(2):273–288, 2019, DOI 10.1093/imaiai/iay009.) This is the precise sense in which "tensor network geometry" and "graphical model factorization" are dual descriptions of the same static joint tensor; neither by itself supplies a causal orientation or update order.
- **Non-closure.** The image of the contraction map need not be closed (Landsberg–Qi–Ye 2012; Barthel–Lu–Friesecke 2022). Hence the Zariski closure (e.g., secant variety / border-rank variety) can contain limit points not representable with finite bond dimension/rank. This is the algebraic-geometry counterpart of border rank strictness (de Silva–Lim 2008).

### 3.3 What algebraic geometry does and does not deliver for NSTC

- It gives exact syntax for **model classes** (images of polynomial maps), **dimension/defect**, **singular loci**, **equations/invariants**, and **generic identifiability**.
- It does not by itself yield global identifiability, finite sample-size identifiability, or a computable classification; equations for secant/tensor-network varieties are known only in special cases, and membership/rank problems can be NP-hard.
- For computational spacetime, "behavior" is usually a set of traces or input--output profiles, not a low-dimensional polynomial parameterization. Applying these tools requires exhibiting a finite observational model and an algebraic parameterization; otherwise statements about "the variety of models" are metaphors.

---

## 4. Cellular automata: definitions, classification, equivalence

### 4.1 Standard CA assumptions (explicit hidden clock/geometry)

A one-dimensional CA on a finite alphabet $A$ is a continuous shift-commuting map $F:A^{\mathbb Z}\to A^{\mathbb Z}$; the Curtis–Hedlund–Lyndon theorem identifies these with maps defined by a finite local rule (Hedlund, "Endomorphisms and automorphisms of the shift dynamical system", *Math. Syst. Theory* 3(4):320–375, 1969, DOI 10.1007/BF01691062). Higher-dimensional CA replace $\mathbb Z$ by $\mathbb Z^d$ (or a finitely generated group). This definition **assumes**: a fixed homogeneous spatial group/lattice, translation invariance, a fixed finite alphabet, and a single global synchronous update applied everywhere. These are substantive physical/geometric assumptions; asynchronous or irregular CA relax them (Fatès, "A guided tour of asynchronous cellular automata", *J. Cellular Automata* 9(5–6):387–416, 2014; arXiv:1406.0792; Schönfisch & de Roos, "Synchronous and asynchronous updating in cellular automata", *BioSystems* 51, 1999).

### 4.2 Classification and undecidability (established)

- **Garden of Eden / pre-injectivity.** On amenable groups (including $\mathbb Z^d$), a CA is surjective iff pre-injective (no two configurations differing on finitely many sites map to the same configuration). Moore proved one direction ("Machine models of self-reproduction", *Proc. Sympos. Appl. Math.* 14:17–33, 1963); Myhill proved the converse (*Proc. Amer. Math. Soc.* 14:685–686, 1963). The amenable-group extension is Ceccherini-Silberstein–Machì–Scarabotti, "Amenable groups and cellular automata", *Ann. Inst. Fourier* 49(2):673–685 (1999), and the book Ceccherini-Silberstein & Coornaert, *Cellular Automata and Groups* (Springer, 2010), DOI 10.1007/978-3-642-14034-1. The equivalence fails on non-amenable groups (e.g., free groups): there exist surjective non-pre-injective and pre-injective non-surjective CA.
- **Decidability boundary for dynamics.**
  - In 1D, injectivity and surjectivity are decidable from the local rule (Amoroso & Patt, "Decision procedures for surjectivity and injectivity of parallel maps for tessellation structures", *J. Comput. Syst. Sci.* 6(5):448–464, 1972, DOI 10.1016/S0022-0000(72)80013-8).
  - In 2D and higher, reversibility is undecidable (Kari, "Reversibility of 2D cellular automata is undecidable", *Physica D* 45(1–3):379–385, 1990, DOI 10.1016/0167-2789(90)90195-U) and surjectivity is undecidable (Kari, "Reversibility and surjectivity problems of cellular automata", *J. Comput. Syst. Sci.* 48(1):149–182, 1994, DOI 10.1016/S0022-0000(05)80025-X).
  - Even in 1D, nilpotency is undecidable (Kari, "The nilpotency problem of one-dimensional cellular automata", *SIAM J. Comput.* 21(3):571–586, 1992, DOI 10.1137/0221036).
  - Topological entropy of CA is uncomputable (Hurd, Kari & Culik, "The topological entropy of cellular automata is uncomputable", *Ergodic Theory Dynam. Systems* 12(2):255–265, 1992, DOI 10.1017/S0143385700006738).
  - Formal classification schemes modelled on Wolfram classes are undecidable: Culik & Yu, "Undecidability of CA classification schemes", *Complex Systems* 2:177–190 (1988).
- **Behavioral heuristics are not theorems.** Wolfram's four classes (*Physica D* 10(1–2):1–35, 1984, DOI 10.1016/0167-2789(84)90245-8) and Li–Packard's empirical rule-space study (*Complex Systems* 4(3):281–297, 1990) are heuristic/empirical descriptions, not a decision procedure. Culik–Yu's formalization shows that broad membership questions in such schemes cannot be decided from the local rule.

### 4.3 Equivalence, simulation, reversibility, universality (established)

- **Conjugacy.** Two CA $F,G$ on full shifts are conjugate if a homeomorphism $h$ satisfies $h\circ F=G\circ h$. Conjugacy preserves most dynamical invariants (periodic points, entropy, limit sets). Deciding conjugacy of one-dimensional one-sided CA is undecidable; the result extends to two-sided CA, including strong/weak conjugacy (Jalonen & Kari, SOFSEM 2018, LNCS 10706:227–238, DOI 10.1007/978-3-319-73117-9_16; arXiv:1710.08111; expanded arXiv:1906.00796, "On the conjugacy problem of cellular automata"). Thus even "same CA up to relabeling/conjugacy" is not algorithmically decidable in general.
- **Universality.** Rule 110 is computation-universal (Cook, "Universality in elementary cellular automata", *Complex Systems* 15(1):1–40, 2004). One-dimensional reversible CA are also computation-universal (Morita & Harao, "Computation universality of one-dimensional reversible (injective) cellular automata", *IEICE Trans.* E72(6):758–762, 1989), and any $d$-dimensional CA can be embedded in a reversible $(d+1)$-dimensional CA (Toffoli, *J. Comput. Syst. Sci.* 15(2):213–231, 1977, DOI 10.1016/S0022-0000(77)80007-X). Reversible block-CA models are developed in Margolus, "Physics-like models of computation", *Physica D* 10(1–2):81–95 (1984), DOI 10.1016/0167-2789(84)90252-5.
- **Equivalence is notion-dependent.** For a general CA, "same behavior" can mean conjugacy, simulation/emulation by a block code, equality of limit sets, decidability of orbit/transitivity properties, or equality of asymptotic entropy; these are not equivalent. Undecidability results above show no single universal algorithmic equivalence can be hoped for without restricting the class or the observational criterion.

### 4.4 Asynchronous CA and schedule equivalence (established qualitative point)

- Fatès's survey distinguishes fully asynchronous (single-site random), $\alpha$-asynchronous, sequential, block-sequential, and time-driven update schemes; they can yield different dynamics for the same local rule, and equivalence depends on what is compared (trajectories, reachable sets, limit cycles, computational robustness). There is no generic schedule-independence theorem. For NSTC, a "local rule" is not a full causal model until the update/admission/scheduling mechanism is specified. (Fatès 2014, arXiv:1406.0792; Schönfisch & de Roos 1999.)

---

## 5. Causal sets and emergent-spacetime analogies

### 5.1 Causal sets: definition and continuum heuristics (established framework; continuum claims conditional)

- **Definition.** A causal set ("causet") is a locally finite partially ordered set $(C,\preceq)$: reflexive/antisymmetric/transitive (or strict irreflexive/transitive), and every interval $[x,y]=\{z:x\preceq z\preceq y\}$ is finite. The proposal "spacetime is a causal set" is Bombelli, Lee, Meyer & Sorkin, "Space-time as a causal set", *Phys. Rev. Lett.* 59(5):521–524 (1987), DOI 10.1103/PhysRevLett.59.521; lectures: Sorkin, "Causal sets: Discrete gravity", arXiv:gr-qc/0309009 (2003); review: Surya, "The causal set approach to quantum gravity", *Living Rev. Relativ.* 22:5 (2019), DOI 10.1007/s41114-019-0023-1, arXiv:1903.11544.
- **Order + number.** In a faithful Poisson "sprinkling" into a Lorentzian spacetime, causal order encodes light-cone/conformal structure and element counts encode spacetime volume up to Poisson fluctuations. This is a continuum-approximation hypothesis (and requires a notion of faithful embedding); it is not a theorem that every locally finite poset approximates a manifold.
- **Dimension estimator.** For $N$ causet elements, let $R$ be the number of related unordered pairs and $r=R/\binom{N}{2}$. For a sprinkling into a $d$-dimensional Minkowski interval, the expected ordering fraction is $f(d)=\Gamma(d+1)\Gamma(d/2)/(2\Gamma(3d/2))$; inverting $r=f(d)$ gives the Myrheim–Meyer dimension estimate (Myrheim, "Statistical geometry", CERN-TH-2538, 1978; Brightwell & Gregory, "Structure of random discrete spacetime", *Phys. Rev. Lett.* 66(3):260–263, 1991, DOI 10.1103/PhysRevLett.66.260; Surya 2019, §2). It is an estimator under continuum/sprinkling assumptions, not an intrinsic dimension of an arbitrary poset.
- **Curvature operator.** Benincasa–Dowker construct a nonlocal causet analogue of the d'Alembertian whose continuum limit approximates $\Box-\tfrac12 R$ in curved-spacetime approximations (*Phys. Rev. Lett.* 104:181301, 2010, DOI 10.1103/PhysRevLett.104.181301; arXiv:1001.2725). This is an asymptotic correspondence result with stated continuum hypotheses, not an exact discrete Einstein equation.
- **Classical sequential growth (CSG).** Rideout–Sorkin construct stochastic growth dynamics on causal sets constrained by internal temporality, Bell causality, and discrete general covariance; the process adds one element at a time and produces a family of coupling parameters (*Phys. Rev. D* 61:024002, 1999/2000, DOI 10.1103/PhysRevD.61.024002; arXiv:gr-qc/9904062v4). Note that the growth parameter is an explicit external "time" label used to define the process; discrete covariance constrains the induced distribution but does not remove the need to state the growth convention. This is a useful precedent for separating a labeling/tick from intrinsic order.

### 5.2 Causal order determines conformal geometry—under hypotheses (established theorem in Lorentzian geometry)

- **Malament's theorem.** Let $(M,g)$ and $(M',g')$ be future- and past-distinguishing spacetimes (time-oriented Lorentzian manifolds, dimension $n>2$). If a bijection $f:M\to M'$ preserves the chronological/causal order in both directions, then $f$ is a smooth conformal isometry: $f^*g'=\Omega^2 g$ for some positive function $\Omega$. Thus causal order determines topology and conformal geometry, but not the metric scale. (Malament, "The class of continuous timelike curves determines the topology of spacetime", *J. Math. Phys.* 18(7):1399–1404, 1977.) Hypotheses are essential: past/future distinguishing (or strong causality in related formulations), manifold structure, and time orientation.
- **Path topology.** For strongly causal spacetimes, Hawking–King–McCarthy define the path topology (finest topology inducing the usual topology on every timelike curve); its homeomorphisms are exactly smooth conformal diffeomorphisms (Theorem 7): "A new topology for curved space-time which incorporates the causal, differential, and conformal structures", *J. Math. Phys.* 17(2):174–181 (1976), DOI 10.1063/1.522874.
- **Alexandrov topology.** The topology generated by chronological diamonds $I^+(p)\cap I^-(q)$ agrees with the manifold topology for strongly causal spacetimes. For a general poset, the order topology/Alexandrov topology is an abstract construction; recovering a manifold requires extra hypotheses (Kronheimer & Penrose, "On the structure of causal spaces", *Math. Proc. Cambridge Philos. Soc.* 63(2):481–501, 1967, DOI 10.1017/S030500410004144X; Malament 1977; Surya 2019).

### 5.3 Poset order dimension vs spacetime dimension (established combinatorics; analogy only)

- Dushnik–Miller dimension of a poset $P$ is the least number of linear orders whose intersection is $P$ ("Partially ordered sets", *Amer. J. Math.* 63:600–610, 1941). In $1+1$ Minkowski spacetime, null coordinates $u=t+x$, $v=t-x$ make causal order the coordinatewise (product) order, i.e. the intersection of two linear orders. Hence a finite poset embeds in $1+1$ Minkowski causal order iff its order dimension is at most 2 (Meyer, "Spherical containment and the Minkowski dimension of partial orders"; see also https://mathweb.ucsd.edu/~dmeyer/research/publications/spherical/spherical.pdf, p. 4). For higher-dimensional Minkowski spacetime, the continuum causal cone is not polyhedral, so order dimension is not automatically the spacetime dimension; causal-set literature distinguishes combinatorial order dimension from the statistical Myrheim–Meyer spacetime-dimension estimator. This is a precise small-dimensional result, not a general "dimension from order" theorem.

### 5.4 Emergent spacetime from entanglement/holography (conditional physics analogies)

These are influential but **not established theorems about computational spacetime**:

- Van Raamsdonk, "Building up spacetime with quantum entanglement", arXiv:1005.3035 (2010): qualitative claim that entanglement reduction disconnects spacetime regions.
- Ryu–Takayanagi, "Holographic derivation of entanglement entropy from AdS/CFT", *Phys. Rev. Lett.* 96:181602 (2006), DOI 10.1103/PhysRevLett.96.181602; arXiv:hep-th/0603001: $S_A=\operatorname{Area}(\gamma_A)/(4G_N)$ for minimal bulk surfaces in AdS/CFT.
- Swingle, "Entanglement renormalization and holography", *Phys. Rev. D* 86:065007 (2012), DOI 10.1103/PhysRevD.86.065007; arXiv:0905.1317: MERA scale structure as a candidate discrete AdS geometry.
- Pastawski–Yoshida–Harlow–Preskill, "Holographic quantum error-correcting codes: Toy models for the bulk/boundary correspondence", *JHEP* 06(2015)149, DOI 10.1007/JHEP06(2015)149; arXiv:1503.06237: perfect-tensor/HaPPY toy models with error correction and Ryu–Takayanagi-like cuts.
- Hayden–Nezami–Qi–Thomas–Walter–Yang, "Holographic duality from random tensor networks", *JHEP* 11(2016)009, DOI 10.1007/JHEP11(2016)009; arXiv:1601.01694: random tensor networks at large bond dimension and minimal-cut/Ising dualities.
- Cao–Carroll–Michalakis, "Space from Hilbert space: Recovering geometry from bulk entanglement", *Phys. Rev. D* 95:024031 (2017), DOI 10.1103/PhysRevD.95.024031; arXiv:1606.08444: proposes an effective distance from mutual information between Hilbert-space factors and reconstructs geometry under special-state assumptions.
- Maldacena–Susskind, "Cool horizons for entangled black holes", *Fortsch. Phys.* 61:781–811 (2013), DOI 10.1002/prop.201300020; arXiv:1306.0533: the conjectural ER=EPR relation; explicitly not a traversable-signaling claim.

**Caveat for NSTC:** these works assume quantum Hilbert-space factorizations, AdS/CFT or random-tensor ensembles, semiclassical geometry, or specific state classes. They do not derive spacetime from generic computation, nor do they supply a causal order/update mechanism. They are useful as inspiration for "constraints from correlations" and "geometry from entanglement", not as prior theorems for the program.

---

## 6. What is established vs. speculative (summary table)

| Area | Established (theorem/formal result) | Conditional / heuristic / speculation |
|---|---|---|
| Tensor factorization | CP/Tucker/TT definitions; Håstad/Hillar–Lim NP-hardness; de Silva–Lim non-closure; border rank via secant varieties; Kolda–Bader survey; Oseledets TT | "Tensor network geometry = physical geometry"; MERA as emergent spacetime |
| Rank & asymptotic spectra | Strassen duality theorem; asymptotic rank/subrank spectral formulas; universal quantum functionals; nonmultiplicativity of ordinary tensor rank; Shannon capacity as min spectral point | Identifying a causal resource cost with a spectral point without checking monotonicity/multiplicativity/additivity; assuming nonmultiplicativity cannot occur |
| Tensor networks | TNS non-closure for cycles without subcritical vertices; closedness of open MPS/TTNS/MERA; non-closed periodic MPS/PEPS; dimension bounds; PEPS contraction #P-complete; area-law bound of ansatz | Area law ⇒ efficient tensor network (false in general, Ge–Eisert); network graph ⇒ geometry |
| Matroids/polymatroids/entropy | Polymatroid axioms; Shannon cone; $\overline{\Gamma_n^*}=\Gamma_n$ for n≤3; strict inclusion and non-polyhedrality for n≥4; infinite non-Shannon inequalities; Ingleton for representable matroids; Vámos not representable/not almost entropic | Treating Shannon-type constraints as complete for n≥4; treating Ingleton as a universal entropy inequality; treating every polymatroid as entropic |
| Algebraic geometry of models | Model varieties/semialgebraic sets; finite components/cell decomposition; secant-variety border rank; generic vs global identifiability; graphical-model/tensor-network duality; algebraic statistics framework | Using generic identifiability as global identifiability; inferring causal structure from an algebraic model alone; "semialgebraic" as an effective classification algorithm |
| Cellular automata | Curtis–Hedlund; Garden of Eden for amenable groups; decidability in 1D for injectivity/surjectivity; undecidability of nilpotency (1D), reversibility/surjectivity (≥2D), conjugacy (1D one-sided), entropy, classification schemes; Rule 110 and reversible universality | Wolfram/Li–Packard classes as formal decidable classes; "same rule" implies same asynchronous dynamics; assuming lattice/synchronous clock is intrinsic |
| Causal sets / emergent spacetime | Locally finite poset definition; Malament/HKM conformal reconstruction under distinguishing/strong causal hypotheses; Myrheim–Meyer as sprinkling estimator; 1+1 order dimension ↔ Minkowski embedding; Benincasa–Dowker continuum limit | Every poset approximates a manifold; order dimension = spacetime dimension; entanglement/holography derives computational spacetime; CSG removes all clock/labeling assumptions |

---

## 7. Implications and open questions for NSTC

1. **Use duality templates carefully.** Strassen's asymptotic spectrum is the cleanest existing example of characterizing a compositional preorder by monotone, additive, multiplicative functionals. NSTC should ask whether causal realization costs form a semiring/preorder with such a dual, and must check nonmultiplicativity and global (not only linear) inequalities rather than assuming a single-letter formula.
2. **Exact vs closure.** Both tensor rank/border rank and tensor-network state sets exhibit non-closedness. For computational spacetime, "realizable" and "realizable in the limit / asymptotically" must be separate predicates; limits may add physically inaccessible boundary points. Relate to the Round-32 marginal-support counterexample: static support/marginal data are not a closed or sufficient behavioral invariant.
3. **Entropy region as a warning and a tool.** The $n\ge4$ entropy cone has infinitely many facets and is non-polyhedral; linear rank inequalities (Ingleton and characteristic-dependent companions) hold only for representable structures; the Vámos rank function is a concrete witness that polymatroid axioms + Ingleton are not enough for entropic realizability. NSTC should use exact entropy-cone/realizability questions only for small $n$ or with explicit certificates, and should not silently equate polymatroidal information with operational correlation.
4. **Model-class and identifiability discipline.** Algebraic statistics provides definitions for parameter identifiability, dimension, and boundary; these apply only after fixing the observational model and parameterization. Generic identifiability is not global identifiability; gauge symmetries (e.g., MPS conjugation) and label swapping must be quotiented explicitly. This matches the NSTC commitment to identify observational equivalence before inferring architecture.
5. **CA classification must be relativized.** The undecidability results concern local-rule-to-property maps over all CA and all lattices. They do not forbid restricted classification theorems (e.g., 1D injectivity/surjectivity decidability; amenable groups; fixed small neighborhoods), but they rule out a universal algorithmic classifier. An NSTC notion of "computational universe equivalence" should specify the observation map and the equivalence criterion (conjugacy, simulation, trace equivalence, asymptotic spectrum) and state whether the parameter space is full or restricted.
6. **Remove hidden clocks/geometries.** Standard CA assumes $\mathbb Z^d$ translation invariance and synchronous global update; causal sets assume a locally finite poset and often an external growth/sprinkling parameter; tensor networks assume a graph contraction/factorization. These are different specializations, not competitors at the same level. A clock-free endogenous-time theory must treat update/admission/scheduling and causal orientation as primitive/derived objects, not as fixed background structure.
7. **Open mathematical questions this survey suggests for the inaugural lab:**
   - Characterize the semiring/preorder of causal realization costs and test whether spectral-point duality holds; find a causal analogue of nonmultiplicativity.
   - Determine whether exact causal-realizability cones on four or more event/record variables fail non-Shannon inequalities in a way that changes minimal memory/communication bounds, and relate to the Round-32/34 exact labs.
   - For finite observational models of distributed machines, compute Zariski/semialgebraic closures and test generic vs global identifiability; identify boundary behaviors analogous to border rank.
   - Define restricted CA/automata classes (bounded neighborhood, fixed dimension, asynchronous schedule families) for which equivalence is decidable, and compare them to conjugacy/simulation hierarchies.
   - Determine which locally finite posets arise as event orders of finite-state asynchronous systems; compare order dimension, Myrheim–Meyer estimates, and computational width/depth; do not assume Lorentzian sprinkling.

---

## 8. Verification and source record

### 8.1 Local computation (replay)

Command run (exact integer arithmetic; no floating point) against the Vámos rank function:

```python
nonbases={frozenset([1,2,3,4]),frozenset([1,2,5,6]),frozenset([3,4,5,6]),frozenset([3,4,7,8]),frozenset([5,6,7,8])}
def r(S):
    S=frozenset(S)
    if len(S)<=3: return len(S)
    if len(S)==4 and S in nonbases: return 3
    return 4
# Ingleton with A={3,4}, B={5,6}, C={1,2}, D={7,8}: LHS 15 < RHS 16
# Zhang-Yeung with A={1,2}, B={7,8}, C={3,4}, D={5,6}: LHS 2 > RHS 1
```

Output: Ingleton violation 15<16; Zhang–Yeung violation $2I(C;D)=2$ versus RHS $=1$. This confirms the Vámos rank function is neither representable (Ingleton necessary) nor almost entropic (Zhang–Yeung, valid for all entropies).

### 8.2 Primary-source access notes

- **Directly fetched/read (at least abstract/full HTML/PDF):** arXiv abs/HTML for 1709.07851v3, 1705.09379v4, 1105.4449, 0911.1393v5, 1104.3602v1, 2101.03148v2, 2108.00031v2, 1210.2812v4, quant-ph/0611050v2, 1302.2994v1; full or large extracts of Landsberg–Qi–Ye (ar5iv), Wigderson–Zuiddam 2025 survey PDF, Robeva–Seigal PDF, Zhang–Yeung 1998 PDF, and several search-retrieved publisher abstract pages.
- **Metadata/publisher/DOI/arXiv record only (no full text inspected):** Strassen 1988; Hillar–Lim 2013; de Silva–Lim 2008; Håstad 1990; Kolda–Bader 2009; Oseledets 2011; Hackbusch 2012; Bernardi et al. 2023; Barthel et al. 2022; Landsberg 2017; Abo–Ottaviani–Peterson 2009; Landsberg–Manivel 2004; most matroid/entropy book/paper records; most CA and causal-set records; all holography/emergent-spacetime records. Their stated results are from abstracts/publisher summaries, not independent full-text theorem verification.
- **Theorem-scope caveats recorded:**
  - Strassen duality is stated for semirings/preorders with technical Strassen-preorder axioms; the modern survey's Theorem 3.22/3.25/3.26 are the precise references used here, not a paraphrase of the original German/French theorem numbering.
  - Christandl–Vrana–Zuiddam quantum functionals are over $\mathbb C$; over other fields, universal spectral points remain different/unknown in general.
  - Christandl–Jensen–Zuiddam's theorem concerns the ordinary tensor product (concatenating legs); do not transfer it to the Kronecker product or to asymptotic rank without checking the paper's stated open questions.
  - Landsberg–Qi–Ye non-closure requires a cycle with no subcritical vertex; trees are closed. Barthel–Lu–Friesecke's closedness statements are for specified TNS families and open-boundary/PBC conventions.
  - Zhang–Yeung, Matúš, and Ingleton statements concern different classes (all entropies vs almost-entropic vs linear-representable ranks); the note keeps them distinct. The exact entropy region vs its closure distinction is essential.
  - Malament/HKM require Lorentzian manifold, time-orientation, and distinguishing/strong causality hypotheses; they recover conformal geometry, not scale or discrete causal order.
  - Wolfram/Li–Packard classes are heuristic, not a theorem of decidability; the formal undecidability results are Culik–Yu and the Kari/Jalonen–Kari line.

### 8.3 Citation keys (web-verifiable)

Tensor/factorization/asymptotic spectra:
- Kolda & Bader 2009, https://doi.org/10.1137/07070111X ; http://kolda.net/publication/TensorReview.pdf
- Oseledets 2011, https://doi.org/10.1137/090752286
- Hackbusch 2012, https://doi.org/10.1007/978-3-642-28027-6
- Håstad 1990, https://doi.org/10.1016/0196-6774(90)90014-6
- de Silva & Lim 2008, https://doi.org/10.1137/06066518X ; https://arxiv.org/abs/math/0607647
- Hillar & Lim 2013, https://doi.org/10.1145/2512329 ; https://arxiv.org/abs/0911.1393
- Strassen 1988, https://doi.org/10.1515/crll.1988.384.102 ; https://eudml.org/doc/153001
- Wigderson & Zuiddam 2025/2026, https://doi.org/10.1090/bull/1880 ; https://www.math.ias.edu/~avi/PUBLICATIONS/Wigderson_Zuiddam_Final_2025.pdf
- Christandl, Vrana & Zuiddam 2023, https://doi.org/10.1090/jams/996 ; https://arxiv.org/abs/1709.07851
- Christandl, Jensen & Zuiddam 2018, https://doi.org/10.1016/j.laa.2017.12.020 ; https://arxiv.org/abs/1705.09379
- Zuiddam 2019, https://doi.org/10.1007/s00493-019-3992-5 ; https://arxiv.org/abs/1807.00169
- Landsberg 2017, https://www.cambridge.org/core/books/geometry-and-complexity-theory/15E3ABA3FF14E1054574663F60250D80
- Abo, Ottaviani & Peterson 2009, https://arxiv.org/abs/math/0607191
- Landsberg & Manivel 2004, https://arxiv.org/abs/math/0311388
- Landsberg, Qi & Ye 2012, https://doi.org/10.26421/QIC12.3-4-12 ; https://arxiv.org/abs/1105.4449
- Barthel, Lu & Friesecke 2022, https://doi.org/10.1007/s11005-022-01552-z ; https://arxiv.org/abs/2108.00031
- Bernardi, De Lazzari & Gesmundo 2023, https://doi.org/10.1142/S0219199722500596 ; https://arxiv.org/abs/2101.03148
- Critch & Morton 2014, https://doi.org/10.3842/SIGMA.2014.095 ; https://arxiv.org/abs/1210.2812
- Schuch, Wolf, Verstraete & Cirac 2007, https://doi.org/10.1103/PhysRevLett.98.140506 ; https://arxiv.org/abs/quant-ph/0611050
- Verstraete, Murg & Cirac 2008, https://doi.org/10.1080/14789940801912366 ; https://arxiv.org/abs/0907.2796
- Vidal 2008, https://doi.org/10.1103/PhysRevLett.101.110501 ; https://arxiv.org/abs/quant-ph/0610099
- Eisert, Cramer & Plenio 2010, https://doi.org/10.1103/RevModPhys.82.277 ; https://arxiv.org/abs/0808.3773
- Ge & Eisert 2016, https://doi.org/10.1088/1367-2630/18/8/083026 ; https://arxiv.org/abs/1411.2995
- Evenbly & Vidal 2011, https://arxiv.org/abs/1106.1082

Matroids/polymatroids/entropy:
- Oxley 2011, https://academic.oup.com/book/34846
- Edmonds 1970, https://citeseerx.ist.psu.edu/viewdoc/summary?doi=10.1.1.454.4060
- Lovász 1983, https://www.scienceopen.com/book?vid=00816209-a35b-48cc-8ad4-581d687e1d46
- Fujishige 2005, https://shop.elsevier.com/books/submodular-functions-and-optimization/fujishige/978-0-444-52086-9
- Yeung 1991, https://doi.org/10.1109/18.79902
- Yeung 2008, https://doi.org/10.1007/978-0-387-79234-7
- Zhang & Yeung 1997, https://doi.org/10.1109/18.641561
- Zhang & Yeung 1998, https://doi.org/10.1109/18.681320 ; https://www.cs.cornell.edu/courses/cs783/2007fa/papers/ZYnonShannon.pdf
- Matúš 2007 TIT, https://doi.org/10.1109/TIT.2006.887090
- Matúš 2007 ISIT, https://doi.org/10.1109/ISIT.2007.4557201
- Dougherty, Freiling & Zeger 2011, https://arxiv.org/abs/1104.3602
- Ingleton 1971, https://portal.mardi4nfdi.de/wiki/Conditions_for_representability_and_transversality_of_matroids
- Hammer, Romashchenko, Shen & Vereshchagin 2000, https://www.sciencedirect.com/science/article/pii/S002200009991677X
- Chan & Yeung 2002, https://doi.org/10.1109/TIT.2002.1013138
- Li, Yeung & Cai 2003, https://doi.org/10.1109/TIT.2002.807289
- Vámos matroid rank data: https://en.wikipedia.org/wiki/V%C3%A1mos_matroid ; Oxley Example 2.1.22; local exact check §2.4.

Algebraic geometry/statistics:
- Lauritzen 1996, https://academic.oup.com/book/53988
- Drton, Sturmfels & Sullivant 2009, https://doi.org/10.1007/978-3-7643-8905-5
- Sullivant 2018, https://doi.org/10.1090/gsm/194
- Allman, Matias & Rhodes 2009, https://doi.org/10.1214/09-AOS689 ; https://arxiv.org/abs/0809.5032
- Robeva & Seigal 2019, https://doi.org/10.1093/imaiai/iay009
- Bochnak, Coste & Roy 1998, https://doi.org/10.1007/978-3-662-03718-8
- van den Dries 1998, https://www.cambridge.org/core/books/tame-topology-and-ominimal-structures/7AC940248AF2B05DA4D33E4FB05C97A2

Cellular automata:
- Hedlund 1969, https://doi.org/10.1007/BF01691062
- Moore 1963 / Myhill 1963 (see Ceccherini-Silberstein & Coornaert 2010, https://doi.org/10.1007/978-3-642-14034-1; and https://www.math.unistra.fr/~coornaer/jac-2010-goe.pdf)
- Ceccherini-Silberstein, Machì & Scarabotti 1999, https://www.numdam.org/item/AIF_1999__49_2_673_0/
- Amoroso & Patt 1972, https://doi.org/10.1016/S0022-0000(72)80013-8
- Kari 1990, https://doi.org/10.1016/0167-2789(90)90195-U
- Kari 1992, https://doi.org/10.1137/0221036
- Kari 1994, https://doi.org/10.1016/S0022-0000(05)80025-X
- Kari 2005, https://www.sciencedirect.com/science/article/pii/S030439750500054X
- Hurd, Kari & Culik 1992, https://doi.org/10.1017/S0143385700006738
- Culik & Yu 1988, https://www.complex-systems.com/abstracts/v02_i02_a02/
- Jalonen & Kari 2018/2020, https://doi.org/10.1007/978-3-319-73117-9_16 ; https://arxiv.org/abs/1710.08111 ; https://arxiv.org/abs/1906.00796
- Cook 2004, https://www.complex-systems.com/pdf/15-1-1.pdf
- Wolfram 1984, https://doi.org/10.1016/0167-2789(84)90245-8
- Li & Packard 1990, https://www.complex-systems.com/abstracts/v04_i03_a03/
- Toffoli 1977, https://doi.org/10.1016/S0022-0000(77)80007-X
- Margolus 1984, https://doi.org/10.1016/0167-2789(84)90252-5
- Morita & Harao 1989, https://globals.ieice.org/en_transactions/transactions/10.1587/e72-e_6_758/_p
- Fatès 2014, https://arxiv.org/abs/1406.0792
- Schönfisch & de Roos 1999, https://www.sciencedirect.com/science/article/abs/pii/S0303264799000258

Causal sets / emergent geometry:
- Bombelli, Lee, Meyer & Sorkin 1987, https://doi.org/10.1103/PhysRevLett.59.521
- Sorkin 2003, https://arxiv.org/abs/gr-qc/0309009
- Surya 2019, https://doi.org/10.1007/s41114-019-0023-1 ; https://arxiv.org/abs/1903.11544
- Myrheim 1978, https://cds.cern.ch/record/293594
- Brightwell & Gregory 1991, https://doi.org/10.1103/PhysRevLett.66.260
- Benincasa & Dowker 2010, https://doi.org/10.1103/PhysRevLett.104.181301 ; https://arxiv.org/abs/1001.2725
- Rideout & Sorkin 2000, https://doi.org/10.1103/PhysRevD.61.024002 ; https://arxiv.org/abs/gr-qc/9904062
- Malament 1977, https://philpapers.org/rec/MALTCO-34 ; https://sites.socsci.uci.edu/~dmalamen/bio/papers/GRSurvey.pdf
- Hawking, King & McCarthy 1976, https://doi.org/10.1063/1.522874
- Kronheimer & Penrose 1967, https://doi.org/10.1017/S030500410004144X
- Dushnik & Miller 1941, https://doi.org/10.2307/2371374
- Meyer, "Spherical containment and the Minkowski dimension of partial orders", https://mathweb.ucsd.edu/~dmeyer/research/publications/spherical/spherical.pdf
- Van Raamsdonk 2010, https://arxiv.org/abs/1005.3035
- Ryu & Takayanagi 2006, https://doi.org/10.1103/PhysRevLett.96.181602 ; https://arxiv.org/abs/hep-th/0603001
- Swingle 2012, https://doi.org/10.1103/PhysRevD.86.065007 ; https://arxiv.org/abs/0905.1317
- Pastawski, Yoshida, Harlow & Preskill 2015, https://doi.org/10.1007/JHEP06(2015)149 ; https://arxiv.org/abs/1503.06237
- Hayden et al. 2016, https://doi.org/10.1007/JHEP11(2016)009 ; https://arxiv.org/abs/1601.01694
- Cao, Carroll & Michalakis 2017, https://doi.org/10.1103/PhysRevD.95.024031 ; https://arxiv.org/abs/1606.08444
- Maldacena & Susskind 2013, https://doi.org/10.1002/prop.201300020 ; https://arxiv.org/abs/1306.0533
