# F2 — Complete spacetime of additive and reversible cellular automata

*Wave 1 independent angle F2. Timeboxed desk report: definitions, exact constructions/proof sketches, counterexamples, and explicitly unverified leads. The executable prototype was not run before the timebox; no numerical claims below depend on it.*

## Orientation record (per `DIRECTION.md`)

1. **Question.** What must a causal fabric have for coherent, extended, generative computation? This angle asks what the *complete spacetime* of additive (linear) and reversible cellular automata teaches about the gap between supplied rule syntax, effective dependence, conserved structure, and geometry.
2. **Alternatives/assumptions.** The 1+1 layered lattice with periodic boundary conditions (or the full bi-infinite shift) is an explicitly declared specialization, not a claimed intrinsic geometry. Competing readings of "dependence": (i) syntactic neighbourhood edges, (ii) counterfactual effective influence (does flipping one event change another?), (iii) realized correlation/invariant constraints in a family of histories. These can come apart.
3. **Progress/boundary/failure.** Progress: exact separations among (i)–(iii) in a solvable family and sharp constructions/counterexamples. Boundary: finite-size accidental reversibility, representation-dependent neighbourhoods, and nontransitive effective influence. Failure: mistaking the syntactic light cone for effective access or treating one finite ring as the whole fabric.
4. **Avoiding proxy progress.** No theorem or experiment counts here; the relevant test is whether the distinctions constrain what a sustained computational fabric must retain.
5. **Unresolved.** Unlabeled reconstruction of geometry, classification of conjugacies, and full literature verification (see Limits).

## 1. Algebraic presentation and complete spacetime

Work over F2 (general finite fields noted). A one-layer additive CA on a periodic ring of N cells is multiplication of a configuration polynomial by a dipolynomial \(\Phi(S)\), modulo \(S^N-1\): \(x^{t+1}=\Phi(S)x^t\) (Martin–Odlyzko–Wolfram 1984, §2, Eqs. (2.3)–(2.5), journal pp. 223–224). The **complete spacetime** is the set of arrays \(x^t_i\) (t in the appropriate range) satisfying these local linear constraints. Because the constraints are linear, every question of dependence, conservation and ensemble correlation is a question about binary linear maps.

Rules used below:
- Rule 60: \(\Phi_{60}=1+S\).
- Rule 90: \(\Phi_{90}=S^{-1}+S=S^{-1}(1+S)^2=S^{-1}\Phi_{60}^2\).
- Rule 150: \(\Phi_{150}=1+S+S^{-1}\) (opposite orientation; conjugate by reflection to \(1+S+S^2\)).

Exact identity: \(\Phi_{90}=S^{-1}\Phi_{60}^2\). Thus even-time samples of a rule-90 spacetime are, up to a spatial shift, a coarse-grained rule-60 spacetime. The same fabric admits different local-rule presentations under time decimation. It also implies \(\Phi_{90}^{2^k}=S^{-2^k}+S^{2^k}\); on a ring of size \(N=2^{k+1}\) the \(2^k\)-th iterate is zero (nilpotent), while on odd N it reduces to a shift-like map on the cyclic component.

## 2. Finite periodic reversibility is a global/topological fact

Let \(\Gamma_1=\gcd(S^N-1,\Phi(S))\). MOW Lemma 4.4 and Theorem 4.2 (journal p. 241) state: a configuration is reachable in one step iff divisible by \(\Gamma_1\), and the fraction reachable is \(2^{-\deg\Gamma_1}\). They explicitly observe that \(\deg\Gamma_1=0\) makes the finite automaton "effectively reversible" (unique predecessor), pp. 241–242.

Consequences (all exact; \(\deg\) counts nonzero roots with multiplicity):
- Rule 90: \(\Gamma_1=(S+1)\) if N odd, \((S+1)^2\) if N even. Never reversible on a ring; image has codimension 1 or 2. For N odd exactly 2 predecessors per reachable state, for N even 4 (MOW Theorems 3.1–3.2, journal pp. 226–227). Tree height \(D_2(N)/2\) (Theorem 3.4, p. 229).
- Rule 60: \(\Gamma_1=S+1\) for every N; never reversible.
- Rule 150: \(1+S+S^{-1}=S^{-1}(S^2+S+1)\). Since \(S^2+S+1\mid S^N-1\) iff \(3\mid N\), **rule 150 is reversible on an N-cycle iff \(3\nmid N\)**. Explicit small cases: N=2 gives the identity; N=4 gives an involution (\(T^2=I\)); N=3 is non-injective with a 2-dimensional kernel (period-3 patterns).
- Same local rule, different topology/size, different reversibility: this is a concrete instance of the MOW/Toffoli–Margolus warning that finite-space behaviour can depend on size and may not reflect the infinite-fabric map (Toffoli–Margolus 1990, §7, pp. 247–248, including the "residual class" and Fig. 10).

**Infinite-fabric theorem (proved here).** For a scalar linear CA over a finite field F_q on the full shift, reversibility holds iff \(\Phi\) is a nonzero scalar times a monomial (i.e. a shift). Proof sketch: if \(\Phi\) has at least two terms, view it as a nonconstant Laurent polynomial; over the algebraic closure \(\overline{F_q}\) it has a common nonzero root tuple \((\alpha_1,\dots,\alpha_d)\) (choose a generic value of all but one variable, then use the fundamental theorem of algebra; handle the independent-of-variable case separately). Every element of \(\overline{F_q}^{*}\) is a root of unity, so \(\alpha_j^{M}=1\) for some M. On the finite periodic box of side M, the F_q-linear system \(\Phi(S)c=0\) has a nonzero solution over \(\overline{F_q}\); rank is unchanged under field extension, so it has a nonzero F_q-valued periodic solution. Thus \(\Phi\) is not injective. Conversely a nonzero scalar monomial is a bijective shift. (Kari's survey covers the Laurent-polynomial criterion for 1D linear CA; the multidimensional extension follows by the same root argument, but primary-source confirmation was not completed.)

## 3. Syntactic dependence vs effective influence vs realized correlations

**Definitions.** An event e=(i,t) *syntactically* influences e′ if there is a directed path in the local update DAG. e *effectively influences* e′ if fixing all events in a Cauchy slice and flipping only the input at e changes the value at e′. A *realized linear correlation* is a linear functional of a spacetime patch that vanishes for every history generated from the allowed initial states (equivalently, a left-kernel vector of the spacetime transfer map); statistical correlations use an ensemble (e.g. uniform independent initial bits).

**Counterexample (nontransitivity).** For rule 90, (0,0) effectively influences both (±1,1), and each of those influences (0,2) through one local tap. But the two paths cancel mod 2: \(x^2_0=x^0_{-2}+x^0_{2}\), independent of \(x^0_0\). Hence effective influence is not transitive and not a causal partial order; its transitive closure strictly overestimates it. The syntactic DAG is transitive but presentation-dependent.

**Exact effective support for rule 90.** From \((S^{-1}+S)^t=\sum_k \binom{t}{k}S^{t-2k}\), the coefficient of offset \(t-2k\) is 1 mod 2 iff \(k\) is a bitwise submask of \(t\) (Lucas). Thus the effective influence set at time t is
\[
\{(t-2k): k\subseteq_{\rm bit} t\},\qquad |\text{support}|=2^{\operatorname{popcount}(t)}.
\]
The boundary offsets ±t are always reachable (unique straight path), but at t=2^m only the two boundary events are influenced, while at t=2^m-1 every parity-compatible site in the cone is influenced. Summing over t<2^m gives \(3^m\) influences, i.e. average support \((2^m)^{\log_2 3}\); this is the combinatorial content of the fractal dimension \(\log_2 3\) reported by MOW (p. 219 and Fig. 1).

**Rule 150.** The effective support is the set of odd coefficients of \((1+S+S^2)^t\). Wolfram 1983 (lead) and Finch–Sebah–Bai 2008 (arXiv:0802.2654, search-result lead) study the count \(g(t)\) of odd trinomial coefficients; the stated recurrence is \(g(2n)=g(n)\), \(g(2n+1)=2g(n)-g(\lfloor n/2\rfloor)\) with \(g(0..7)=1,3,3,5,3,7,5,7\). This was not independently verified from the primary PDF before the timebox; the qualitative conclusion (sparse fractal support inside a speed-1 syntactic cone) is robust but the exact sequence is flagged.

**Realized correlations.** For a uniform independent initial state and a finite patch, output bits are linear forms. Two distinct output events are pairwise independent exactly when their coefficient vectors (rows) differ; otherwise they are equal/complementary. In rule 90, same-time rows are distinct translates of a finite set, so **all distinct same-time events are pairwise independent**, yet they satisfy strong higher-order relations; and for every t≥1 the global parity \(\sum_i x^t_i\) is forced to 0 because each previous cell is counted twice. Thus absence of pairwise correlation does not mean absence of causal dependence or constraint. A single-seed spacetime realizes a Sierpinski pattern; a random ensemble realizes global parity constraints and vanishing pairwise correlations at once. These are different notions and must be reported separately.

## 4. Reversible dynamics: second-order and block rules

**Second-order rule 90 (R2).** Add one memory layer:
\[
x^{t+1}_i=x^t_{i-1}+x^t_{i+1}+x^{t-1}_i\pmod2,\qquad A=S+S^{-1}.
\]
Toffoli–Margolus (1990, §5.4, Eqs. (12)–(17), pp. 238–240) show generally that \(q^{t+1}=\tau q^t-q^{t-1}\) is invertible for arbitrary \(\tau\), with inverse \(q^{t-1}=\tau q^t-q^{t+1}\); state pairs \((q^{t-1},q^t)\) yield an ordinary CA on \(A\times A\). MOW §4E (journal pp. 246–247) states that second-order additive CA with \(\Phi_2=-1\) is reversible for all N and k; for \(\Phi_1=S+S^{-1}\) and k=2 it reports maximal period \(2^{N/2}\) for even N and \(2^N\) for odd N (claimed there, proof for k=2 "straightforward"; not re-derived here).

R2 has exact conserved structure: with \(P_t=\sum_i x^t_i\), summing the recurrence gives \(P_{t+1}=P_{t-1}\), so \(P_{t-1}+P_t\) is invariant (checkerboard parity). On even N the period-2 vector is fixed by A, giving an additional alternating-parity invariant. These are global linear charges compatible with bijectivity. Global reversibility does **not** imply every local distinction is recoverable from a single later cell: an impulse from (0,0) with zero previous layer has \(x^1=A\delta\), \(x^2=(A^2+1)\delta\), \(x^3=A^3\delta=S^3+S+S^{-1}+S^{-3}\), so (0,0) has zero effective influence on (0,3) even though the global perturbation never vanishes. Thus reversibility preserves the whole configuration, not each site's information locally.

**Partitioned/block CA.** Toffoli–Margolus §5.5 (pp. 240–241) show: if a local block map is invertible, alternating between even and odd partitions gives a globally invertible dynamics that transports information; two steps can be recast as an ordinary CA on super-cells (footnote 11, p. 241), and the same spacetime is a lattice gas (p. 244). They also exhibit a reversible CA whose forward syntactic radius is n and inverse radius is 1 (Eqs. (19)–(20), p. 248; the "light cone" is much wider in one time direction), a sharp counterexample to reading causal geometry from one presentation. A simple 1D binary block construction — apply \(\phi(a,b)=(a,a\oplus b)\) alternately on pairs (2k,2k+1) and (2k-1,2k) — is an additive reversible block rule worth prototyping; it was not run before the timebox.

**Conserved structures in reversible systems.** Reversibility conserves the uniform measure and preserves the entire history, but admits extra additive invariants. Toffoli–Margolus pp. 244–246 discuss lattice-gas conserved quantities and "spurious conservations" (e.g. HPP's row/column momentum components), and note that quantities obscure in a second-order presentation become visible in a lattice-gas presentation. Hattori–Takesue (1991) gives a general framework for additive conserved quantities (search-result lead; not read in full). So neither reversibility nor conservation determines the other without specifying the observable algebra.

## 5. Representation-independence and limits

- **Presentation changes:** neighbourhood radius and syntactic cone depend on time sampling, block grouping, superlattice pitch, and alphabet encoding; the same history can appear as a second-order rule, a partitioned rule, or a lattice gas. Twisted boundary conditions (MOW §4F, journal p. 247) leave the state-transition diagram structure unchanged while changing individual evolution.
- **Invariants that survive:** the algebraic reachability criterion (gcd with \(S^N-1\)), kernel/fixed spaces, and the effective influence relation are intrinsic to the full labelled spacetime, though "labelled" already supplies coordinates; removing labels and reconstructing adjacency from the fabric is open.
- **Counterexamples collected here:** (C1) effective influence is not transitive (rule 90 at t=2); (C2) syntactic cone is not effective support (dyadic rule-90 holes); (C3) pairwise independence coexists with deterministic global parity; (C4) same local rule reversible on some N and not others (rule 150); (C5) infinite-fabric reversibility forces monomial rules; (C6) reversible CA can have asymmetric forward/backward cones and local influence cancellations.
- **Declared specialization caveat:** all results above concern supplied 1+1 lattice/periodic presentations. They show what a causal fabric must distinguish (syntactic vs effective vs statistically realized dependence, global vs local reversibility), not that the layered lattice is forced.

## Primary sources consulted

1. O. Martin, A. M. Odlyzko, S. Wolfram, "Algebraic Properties of Cellular Automata", *Comm. Math. Phys.* **93**(2), 219–258 (1984). DOI 10.1007/BF01223745. Read PDF at https://www-users.cse.umn.edu/~odlyzko/doc/arch/cellular.automata.pdf. Used: §2 Eqs. (2.3)–(2.5), pp. 223–224; §3 Eqs. (3.1)–(3.3), pp. 225–226; Theorems 3.1–3.2, pp. 226–227; Theorem 3.4, p. 229; Lemma 4.4, Theorem 4.2, pp. 241–242; §4E Eq. (4.11) and second-order claims, pp. 246–247; §4F, p. 247; fractal dimension log2 3, p. 219.
2. T. Toffoli, N. Margolus, "Invertible cellular automata: a review", *Physica D* **45**(1–3), 229–253 (1990). DOI 10.1016/0167-2789(90)90185-R. Read PDF at https://people.csail.mit.edu/nhm/ica.pdf. Used: invertibility definition p. 231; Lemma 4.1 (Richardson) and Theorem 4.3 p. 235; §5.4 Eq. (12)–(17), pp. 238–240; §5.5 pp. 240–241 and footnote 11 p. 241; lattice-gas/second-order conservation pp. 244–246; §7 finite-size vs infinite and residual class pp. 247–248; asymmetric light-cone construction Eqs. (19)–(20) p. 248.
3. S. Wolfram, "Statistical mechanics of cellular automata", *Rev. Mod. Phys.* **55**, 601–644 (1983). DOI 10.1103/RevModPhys.55.601. Search-result lead only; MOW p. 219 independently states the log2 3 dimension.
4. S. Finch, P. Sebah, Z.-Q. Bai, "Odd Entries in Pascal's Trinomial Triangle", arXiv:0802.2654 (2008). Search-result lead only; recurrence quoted above was not verified against the PDF before the timebox.
5. K. Hattori, S. Takesue, "Additive conserved quantities in discrete-time lattice dynamical systems", *Physica D* **49**(3), 295–322 (1991). DOI 10.1016/0167-2789(91)90150-8. Search-result lead only; not read in full.
6. J. Kari, "Theory of cellular automata: a survey", *Theoretical Computer Science* **334** (2005), 3–33; PDF lead https://ibisc.univ-evry.fr/~hutzler/Cours/IMBI_MPS/Kari05.pdf. Search-result lead only; the monomial criterion is proved directly in §2 above, and primary-page verification remains open.

## Limits / next safe steps

- Run the intended small F2 linear-algebra/impulse/ensemble prototype to confirm all finite-ring tables, R2 periods, and the candidate block rule; no numerical verification was performed.
- Verify Finch–Sebah–Bai recurrence and Kari's exact theorem statements against the primary PDFs.
- Test whether rule 90 and rule 60/150 are inequivalent under any local spacetime conjugacy (periodic-point and kernel counts already obstruct naive conjugacies).
- Attempt label-free reconstruction of local adjacency and effective cones from complete spacetime patches, and compare geometric vs low-diameter presentations as required by `DIRECTION.md`.
