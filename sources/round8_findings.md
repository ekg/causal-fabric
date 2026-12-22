# Lane S1 — Round 8 targeted primary-source audit (targets A, B, C)

Targeted primary-source audit for (A) arbitrary-SLP additive/affine CA single-cell prediction, (B) Rule 110 ring simulation / Neary–Woods–Cook / fixed binary radius-one vs q-ary / compressed CA hardness, and (C) clock-free partial-observation/feedback realization, stochastic/partial-observation transducers, interface automata/feedback.

Structured ledger with exact versions, theorem numbers, hypotheses and URLs: `sources/round8_sources.md`. Claim rows: `sources/round8_claims.tsv`.

**Reading convention.** “Direct evidence” = definition/theorem/quote read in the extracted primary text. “Reported” = abstract/metadata/search snippet or explicit citation in an inspected source, without full-text inspection. “Researcher inference” = derivation/audit judgement by this lane, not stated by a source. “Conditional” = depends on an unverified assumption.

**Validation note.** Four `source_check` batches (Neary–Woods unary/bounded config; Allouche et al. Theorem 1; Tripakis et al. Moore/feedback; Reissig–Weber–Rungger Def V.2/Thm V.4/V.5) returned **unclear (confidence 0.30)** because automated semantic-support assessment was unavailable; retrieved passages corroborated the claims and were checked manually against the fetched primary PDFs. Fetch failures this round: Ollinger–Richard 2011 PDF (aborted), Mateus–Qiu–Li 2012 (HTTP 403), and ScienceDirect pages for Sutner 1995 / Carlyle–Paz 1971. This is a tool limitation, not a contradiction. The Round-7/7B internal reports are not present in `sources/` in this worktree; their internal theorems (e.g. the `O(g+log N+log T)` canonical-dyadic query and the Θ(T) arbitrary-SLP support claim) could not be re-inspected here and are treated as internal context, not primary evidence.

---

## Summary

**Target A.** No primary source was found that solves or lower-bounds the SLP/grammar-compressed additive/affine single-cell query. The two relevant exact literatures are (i) automaticity of linear-CA spacetime diagrams: Allouche–von Haeseler–Peitgen–Petersen–Skordev (TCS 1997, Theorem 1) give a complete `k`-automaticity classification for one-sided polynomial linear CA modulo `m` with fixed polynomial initial conditions, and Rowland–Yassawi (Canad. J. Math. 2020, Theorem 3.5, Corollary 3.15) prove constructively that `p`-automatic initial conditions on `F_p^Z` yield automatic spacetime diagrams; and (ii) the Frobenius/Lucas expansion of Φ^T (Martin–Odlyzko–Wolfram 1984, Eq. 3.3), which has `2^{popcount(T)}` terms (worst case `T`). Neither addresses an arbitrary SLP row, and the term count is a property of the linear form, not a lower bound. SLP evaluation barriers (fixed FSA acceptance PTIME-complete; fixed DCFL membership PSPACE-complete; grammar random-access lower bounds) are query-specific and do not transfer automatically. Novelty is the exact compressed problem and any matched query algorithm/lower bound, not the ingredients.

**Target B.** Neary–Woods (2006) Theorem 1 is **logspace-complete for P with `t` in unary**, using a bounded initial configuration of size `O(t)` (Lemma 3 explicitly repeats a constant word `O(t)` times on the left and the cyclic-tag program `O(t)` times on the right). Cook (2004) has no numbered theorem and uses an infinite periodic ether; Cook (2009) gives an explicit compiler with periodic left and right sides. Lindgren–Nordahl (1990) show q-ary radius-1 universal CAs exist (7 states; later 6; 4-state intrinsically universal CA via Ollinger–Richard) but that **no binary radius-1 CA is computation universal from a quiescent background** — Rule 110's universality requires the periodic ether. There is no conflict with Neary–Woods because their finite block grows with `t`; it is not a fixed seed for unbounded computation. No published binary-`T` (or SLP-compressed) CA hardness theorem was found; online claims of EXPTIME-completeness lack a primary source. Rule 110 computation on rings is informally prior (Martínez et al. 2016), and a formal ring lift for bounded-time simulation is an elementary finite-cone/padding lemma, not a published theorem.

**Target C.** Feedback + partial observation has two very strong priors: relational interfaces (Tripakis et al.: feedback defined only for Moore inputs; Theorem 7 well-formedness preserved; Example 8/9 well-formability not preserved; Theorem 13 refinement preserved only if both interfaces are Moore; Example 10 Mooreness not preserved by refinement) and feedback refinement relations (Reissig–Weber–Rungger: Definition V.2, Theorem V.4 behavioral inclusion, Theorem V.5 necessity, Examples IV.1–IV.2 showing alternating simulation is inadequate under quantized observation). For stochastic/partial-observation realization, minimal linear/quasi-HMM dimension is the Hankel rank (Fliess; CSLib Lean formalization), but a valid nonnegative HMM may need larger dimension, and Sontag (1975) Theorem 1.2 shows finite rank is undecidable for recursively specified probabilistic word functions. No prior exact clock-free interface realization **cost** theorem with partial observation, feedback and quotient-vs-arbitrary replacement was found; the plausible novel core is the cost/interface theorem, finite witnesses and Lean formalization.

---

## Findings — Track A

### A1. Complete `k`-automaticity classification for one-sided linear CA modulo `m`
- **Claim.** For `R(X), A(X) in Z[X]` and `m >= 2`, with `A` not `m`-trivial, the double sequence `r(n,t)` from `A(X)R(X)^t = sum_{n>=0} r(n,t)X^n` satisfies: if `chi` = number of primes `p|m` with `R mod p` not a monomial, then (i) `chi >= 2` ⇒ not `k`-automatic for any `k >= 2`; (ii) `chi = 1` ⇒ `p^a`-automatic for every `a >= 1` and not automatic for other bases; (iii) `chi = 0` ⇒ `k`-automatic for every `k >= 2`. Equivalently (Corollary 1), automaticity holds iff some nonzero power of `R` is `k`-Fermat.
- **Sources.** Allouche–von Haeseler–Peitgen–Petersen–Skordev 1997, TCS 188(1–2):195–209, DOI 10.1016/S0304-3975(96)00298-8; URL https://webusers.imj-prg.fr/~jean-paul.allouche/ahpps97.pdf . Lemma 1 (slice lemma), Lemma 2, Theorem 1, Corollaries 1–2.
- **Support.** Direct evidence (full PDF).
- **Confidence.** High.
- **Interpretation (researcher).** This is a prior theorem about a **fixed polynomial** initial condition on a **half-line** (`n >= 0`), not a periodic ring and not an SLP-compressed row. For a fixed prime field GF(2) it does imply the coefficient kernel is 2-automatic, but it gives no state-count-in-`g` query algorithm. Also note the composite-`m` negative cases: “linear CA spacetime is always automatic” is false for general `m`.

### A2. Constructive automaticity for bi-infinite `F_p` linear CA from automatic initial conditions
- **Claim.** If `u in F_p^Z` is `(-p)`-automatic, then the spacetime diagram of a linear CA `Phi` is `[−p,p]`-automatic; more precisely, if `(u_m)_{m>=0}` is `p`-automatic and `u_m = 0` for `m <= -1`, the generating function of `ST_Phi(u)` is algebraic over `F_p(x,y)` and has finite `[p,p]`-kernel (Theorem 3.5); the general `(-p)`-automatic case gives `[−p,p]`-automaticity (Corollary 3.15). The construction is effective: an automaton for the initial condition yields an automaton for the diagram.
- **Sources.** Rowland–Yassawi, Canad. J. Math. 72(6):1691–1726 (2020), DOI 10.4153/S0008414X19000488, arXiv:1811.01256v3; https://arxiv.org/abs/1811.01256 . Theorem 3.1 (Christol/Salon), Theorem 3.4, Theorem 3.5, Corollary 3.15, Example 3.11.
- **Support.** Direct evidence (full PDF).
- **Confidence.** High.
- **Interpretation (researcher).** Prior art for the automatic-kernel side of additive prediction. The input model is an automatic initial row (a DFAO), not an SLP; the automaton size depends on the initial-condition automaton. An SLP-compressed arbitrary binary row need not be `p`-automatic, so this theorem does not apply to the Round-8 target.

### A3. Frobenius/Lucas expansion and the `Θ(T)` support
- **Claim.** Over GF(2), `Phi^T = prod_{k: T_k=1} (x^{2^k}+x^{-2^k})` for Rule 90; the coefficient of `x^d` is the parity of the number of signed-digit representations `d = sum ε_k 2^k`, so the single-cell dependency support has exactly `2^{popcount(T)}` distinct offsets on an infinite line (and on a ring with `N > 2T`). For `T = 2^m - 1` this is `T` offsets.
- **Sources.** Martin–Odlyzko–Wolfram 1984, Comm. Math. Phys. 93:219–258, Eq. (3.3) (Round-7 direct audit); standard Lucas theorem (background; no separate fetch).
- **Support.** Direct evidence for the identity (Round 7); researcher inference for the exact support-size formulation.
- **Confidence.** High for the identity and the worst-case `2^{popcount(T)} = T` count.
- **Interpretation (researcher).** `Θ(T)` support is **not** an algorithmic lower bound. An algorithm may compute the parity of many positions from the SLP without reading each position (e.g. via dyadic block/monoid summaries); the support count only bounds naive term enumeration. This distinction must be preserved in Round-8 claims.

### A4. SLP random access and the naive additive query bound
- **Claim.** Given an SLP of size `g` for a binary word of length `N`, one can return the `j`-th character in `O(log N)` time with `O(g)` space (Bille et al.). Combining with the Frobenius expansion gives a single-cell Rule-90 query in `O(2^{popcount(T)} log N)` time.
- **Sources.** Bille–Landau–Raman–Sadakane–Satti–Weimann, SODA 2011 / SIAM J. Comput. 2015 (reported; Lemma 7 in Chen–Verbin–Yu arXiv:1203.1080v2, https://arxiv.org/pdf/1203.1080); Chen–Verbin–Yu Theorems 3–5 for cell-probe lower bounds; recent random-access trade-offs at ICALP 2026, LIPIcs 374 article 86 (search-level).
- **Support.** Direct evidence for the Lemma-7 statement (read in Chen–Verbin–Yu, Round 7); researcher inference for the composition.
- **Confidence.** High for the naive bound; medium for “no better algorithm”.
- **Interpretation (researcher).** The naive bound is polynomial in `N, log T` (whole-row shift-XOR per set bit is `O(N log T)`), but not in `log N`. The cell-probe lower bounds are data-structure bounds for random access, not query lower bounds for a CA cell.

### A5. Compressed-query landscape is query-specific
- **Claim.** (i) Deciding if an SLP word is accepted by a fixed 5-state FSA is PTIME-complete (Markey–Schnoebelen Theorem 2, IPL 2004), with an `O(|P||A|^3)` upper bound (Proposition 1). (ii) Fixed deterministic context-free compressed membership is PSPACE-complete (Lohrey 2006 Corollary 6.7; deterministic linear used in the construction; exact wording flagged in Round 7). (iii) Regular string-to-string transducers are compatible with SLP compression, polyregular functions are not (Bojańczyk–Lohrey, ICALP 2026, Theorems 6, 10 and Lemma 13).
- **Sources.** Markey–Schnoebelen https://lsv.ens-paris-saclay.fr/Publis/PAPERS/PDF/MarSch-IPL2004.pdf ; Lohrey https://epubs.siam.org/doi/abs/10.1137/S0097539704445950 ; Bojańczyk–Lohrey https://drops.dagstuhl.de/storage/00lipics/lipics-vol374-icalp2026/html/LIPIcs.ICALP.2026.170/LIPIcs.ICALP.2026.170.html .
- **Support.** Direct for Markey–Schnoebelen and Bojańczyk–Lohrey; reported for Lohrey Cor. 6.7.
- **Confidence.** High / medium-high.
- **Interpretation (researcher).** There is no uniform answer to “compressed evaluation without expansion”; a CA query lower bound must be a reduction in the same model (SLP + position-weighted linear functional), not a citation to FSA/DCFL membership hardness. Bojańczyk–Lohrey's regular transducers do not directly evaluate position-dependent weights.

### A6. Structural shortcuts for nonlinear CAs are prior art (Moore–Pnin)
- **Claim.** A CA that is an iterated quasidirect product of a control CA and non-autonomous additive components is in `ACC^1` if the control CA is; any CA whose algebra is a solvable group is in `ACC^1`; any nilpotent-group CA is in LOGSPACE-uniform `ACC^0`; word-defined rules on solvable/nilpotent groups inherit these bounds. Parallel depth is `O(log^2 t)` with binary gates or `O(log t)` with unbounded `sum mod p` gates; non-solvable groups such as `A_5` are conjectured P-complete.
- **Sources.** Moore–Pnin, Physica D 111 (1998) 27–41, arXiv:patt-sol/9701008; https://arxiv.org/abs/patt-sol/9701008 . Theorems 1, 2, 3, 4 and the Conjecture.
- **Support.** Direct evidence (full PDF).
- **Confidence.** High.
- **Interpretation (researcher).** This is the closest prior art to “some nonlinear rules have structural prediction shortcuts”. It is parallel-time prediction with circuit size `poly(t)`, not `poly(g, log N, log T)` with an SLP row; it does not give a query algorithm in the compressed model.

### A7. No prior SLP-compressed additive/affine query theorem found
- **Claim.** No source was found that studies fixed additive/affine radius-one CA, an SLP-compressed initial row of size `g`, a cell index `i`, and binary `T`, and proves upper or lower bounds in `g, log N, log T`. Searches for SLP/grammar-compressed CA prediction returned only general SLP query results and additive-CA algebra (automaticity/Frobenius), not the combined problem.
- **Sources.** Searches (web_search) for “SLP-compressed cellular automata”, “grammar-compressed cellular automaton”, “straight-line program cellular automaton prediction”, “automatic sequence straight-line program”; plus R8A-S02/S03/S06.
- **Support.** Researcher inference from search (search-based absence, not proof).
- **Confidence.** Medium.
- **Interpretation (researcher).** The novelty of Track A is the problem and any matched query theorem. The automaticity and Frobenius ingredients are prior; claiming novelty for “additive CA spacetime is automatic” or for the `2^{popcount(T)}` expansion would be wrong.

### A8. Periodic ring with `N` in binary is not covered by automaticity theorems
- **Claim.** Allouche et al. work on a half-line with polynomial initial conditions; Rowland–Yassawi work on the bi-infinite line with automatic initial conditions. On a ring of `N` sites, the query coefficient is the periodization `c_T((i-j) mod N) = sum_q a_T(i-j+qN)`. For arbitrary `N` not a power of the automaton base, the automaton for this folded sequence can have size `O(N)` (subsequence along an arithmetic progression / modular folding), which is exponential in `g`.
- **Sources.** This is an inference from R8A-S02, R8A-S03's infinite-line models and standard automatic-sequence closure properties (no source states the ring/`N`-binary query result).
- **Support.** Researcher inference.
- **Confidence.** Medium (the structural observation is standard; the precise automaton-size claim was not verified in a primary source).
- **Interpretation (researcher).** This is the most decision-relevant gap for Track A: an algorithm that works on the infinite line via an automatic kernel may not lift to a ring with `N` arbitrary; conversely, this folding is a plausible location of hardness. Any Round-8 theorem must state boundary conditions (ring vs infinite zero-background) and whether `N` is in binary.

### A9. Formalization scope (Track A)
- **Claim.** CSLib (Lean) formalizes Fliess's theorem: finite Hankel rank over a field equals the minimal linear-representation dimension (`Series.exists_minimal_rep`, `Series.hankelRank_eq_finrank_hankelRowSpace`, `Rep.hankelRank_le`). No Lean/Coq/Isabelle formalization was found for the automaticity theorems of Allouche et al. or Rowland–Yassawi, for Martin–Odlyzko–Wolfram, or for any SLP-CA query theorem.
- **Sources.** https://www.cslib.io/cslib-frontier/CslibFrontier/Computability/Automata/Weighted/Hankel.html ; searches.
- **Support.** Direct (CSLib page); search-based for absence.
- **Confidence.** High for CSLib; medium for absence.

---

## Findings — Track B

### B1. Neary–Woods: unary-`t` P-completeness with a bounded (size `O(t)`) initial configuration
- **Claim.** Definition 1 takes `t` **in unary**; Theorem 1 states Rule 110 prediction is logspace complete for P; upper bound `O(t^2)`; hardness via TM → clockwise TM (`O(T^2)`, Lemma 1) → cyclic tag system (`O(|Q|T^2 log T)`, Lemma 2) → Rule 110 (Cook). Lemma 3's reduction writes the Rule 110 input as `O(|<x_R>|)` contiguous cells starting at `p_0`; on the left a constant word (Cook's ossifiers) is repeated `O(t)` times and on the right the cyclic tag system program is written `O(t)` times.
- **Sources.** Neary–Woods, BCRI 04/2006, April 2006, 12 pp.; ICALP 2006 LNCS 4051:132–143; https://dna.hamilton.ie/assets/dw/NearyWoodsBCRI-04-06.pdf . Definition 1, Theorem 1, Lemmas 1–3, footnote 3.
- **Support.** Direct evidence (full PDF).
- **Confidence.** High.
- **Interpretation (researcher).** “Bounded initial configuration” means **finitely supported with size `O(t)`**, not a fixed-size seed for unbounded-time computation. For binary `T`, this row has length exponential in the input. Because it consists of `O(t)` repetitions of fixed words plus a program of polynomial size in the input, it is plausibly SLP-compressible in `O(poly(input) + log t)` — this is the key observation for a compressed-input reduction. It is not stated in the paper.

### B2. Cook 2004: unnumbered weak universality, periodic background
- **Claim.** Cook 2004 proves Rule 110 universal computation with no numbered theorem; the construction uses fixed repeating background patterns to the left and right; Section 4.6 gives undecidable questions; no intrinsic universality claim; standard/weak universality only.
- **Sources.** Cook, Complex Systems 15(1):1–40 (2004), DOI 10.25088/ComplexSystems.15.1.1; https://content.wolfram.com/sites/13/2023/02/15-1-1.pdf (Round-7 direct audit).
- **Support.** Direct evidence (Round 7).
- **Confidence.** High.

### B3. Cook 2009: explicit compiler with periodic left/right sides
- **Claim.** Cook's explicit compiler produces an initial state consisting of “a periodic sequence of bits on the left, followed by a central sequence, followed by a periodic sequence on the right.” The left periodic block is `[A]^v B [A]^13 B [A]^11 B [A]^12 B` with `v` linear in the appendants (`76·total Y + 80·total N + 60·nonempty appendants + 43·empty appendants`); the right periodic side is built from the appendant list. The compiler is polynomial time (using Neary–Woods). If a direct tag/cyclic-tag compilation has no bound on consecutive empty/rejected appendants, the periodic-left construction is not possible without a linearly growing `v`/more complicated left side.
- **Sources.** Cook, EPTCS 1 (2009) 31–55, DOI 10.4204/EPTCS.1.4, arXiv:0906.3248; https://arxiv.org/pdf/0906.3248 . Sections 1.2–1.5.
- **Support.** Direct evidence (full PDF).
- **Confidence.** High.
- **Interpretation (researcher).** This gives the exact finite-period structure to wrap on a ring or compress with an SLP; the periods depend on the compiled program, not on `t`. For TM-compiled cyclic tag systems the periodic-left hypothesis is guaranteed, so the structure is uniform enough for a ring construction. Boundary/seam phase alignment must still be checked.

### B4. Lindgren–Nordahl: q-ary universality, quiescent-background binary impossibility
- **Claim.** Universal 1D CAs exist with 7 states (`r=1`) and 4 states (`r=2`) using periodic backgrounds; an `(m,n)` Turing machine is simulated by an `r=1` CA with `m+n+2` states; universal `(k,r) = (7,1),(4,2),(3,4),(2,8)` vs previously known `(14,1),(4,4),(3,6),(2,10)`. With the more restricted notion of simulation in a quiescent background, they state no one-dimensional `k=2, r=1` CA rule can be computation universal (a simplification of Codd's argument), and that Rule 110 requires a periodic background for particle propagation.
- **Sources.** Lindgren–Nordahl, Complex Systems 4(3):299–318 (1990); https://wpmedia.wolfram.com/sites/13/2018/02/04-3-4.pdf (abstract and Sections 1–4; no numbered theorems found in extraction).
- **Support.** Direct evidence.
- **Confidence.** High for the quoted statements; the quiescent-background impossibility is asserted, not proved in the extracted sections.
- **Interpretation (researcher).** This does **not** contradict Neary–Woods: universal computation from a fixed finite seed for unbounded time is a different requirement from bounded-time prediction where the finite block size grows as `O(t)`. The distinction must be explicit in any Ring/H1/H110 argument.

### B5. Fixed binary radius-one vs q-ary
- **Claim.** Fixed q-ary radius-one universal CAs have been known since Smith (1971, 7-state periodic background per Neary–Woods/Lindgren–Nordahl) and Lindgren–Nordahl (7 states), improved by Ollinger (2002, 6 states). Ollinger–Richard construct a 4-state intrinsically universal 1D CA (`r=1`). Rule 110 remains the simplest known binary radius-one universal CA; its intrinsic universality was explicitly open as of Ollinger (2009) Open Problem 8 (“the construction cannot be used to prove intrinsic universality of rule 110”), and no later IU proof was found. P-completeness for fixed q-ary radius-one CAs is reported in Neary–Woods p. 2 (7 states; 6 states) and the P-completeness compendium, based on Greenlaw–Hoover–Ruzzo.
- **Sources.** Neary–Woods p. 2; Lindgren–Nordahl 1990; Ollinger 2009 EPTCS 1:199–204, DOI 10.4204/EPTCS.1.19, https://arxiv.org/pdf/0906.3213 (Theorem 6, Theorem 7, Open Problem 8); Albert–Čulík 1987 Complex Systems 1(1):1–16, https://content.wolfram.com/sites/13/2018/02/01-1-1.pdf ; Ollinger 2002 reported.
- **Support.** Direct for LN, Ollinger 2009, Albert–Čulík; reported for Ollinger 2002 and Greenlaw et al.
- **Confidence.** High.
- **Interpretation (researcher).** For a compressed-hardness proof, a fixed q-ary intrinsically universal rule (4 states) is an easier simulation target than binary Rule 110, but produces a different theorem. Binary radius-one is only known to be universal via Rule 110, and its IU status is open. Do not conflate “P-complete unary prediction” with “intrinsically universal”.

### B6. Ollinger's “verification problem” is not bounded-time single-cell prediction
- **Claim.** Ollinger 2009 Theorem 10 states the “verification problem” is P-complete for any intrinsically universal CA; the paper defines it as: given a CA, a finite pattern and a state, decide if the state is obtained by iterating the local rule on the pattern until it consists of only one state. This is a different decision problem from `w_T[i]` with `T` binary/unary.
- **Sources.** Ollinger 2009, Theorem 10 and Section 4.
- **Support.** Direct evidence.
- **Confidence.** High.
- **Interpretation (researcher).** Do not cite Ollinger Theorem 10 (or Ollinger–Richard 2011 Theorem 12) as a binary-`T` or compressed prediction theorem. Neary–Woods Theorem 11 is the only unary Rule 110 prediction citation.

### B7. Moore 1997 majority-vote: dimension wording discrepancy
- **Claim.** Moore's abstract says majority-vote CAs are P-complete “in three or more dimensions”; Neary–Woods p. 2 says “dimension `d > 3`”. The published J. Stat. Phys. reference is 88:795–805 (1997).
- **Sources.** https://arxiv.org/abs/cond-mat/9701118 ; Neary–Woods p. 2.
- **Support.** Direct evidence (abstract); contradiction recorded.
- **Confidence.** High for the abstract wording; the published version was not fetched.

### B8. Informal prior for Rule 110 on rings
- **Claim.** Martínez et al. 2016 describe a “cellular automaton collider” built of rings of 1D CAs and state “We consider periodic boundaries, i.e. first and last cells of a 1D array are neighbours,” then show cyclic tag system computation in Rule 110 on rings via gliders and supercolliders. The paper is constructive/figurative, with no theorem, no correctness proof for finite time, no complexity reduction, and no compressed input. It cites their earlier *Computing on Rings* (2012).
- **Sources.** arXiv:1609.05240v1; chapter in A. Adamatzky (ed.), Advances in Unconventional Computing Vol. I, Springer 2016, pp. 391–428; HTML https://arxiv.org/html/1609.05240v1 ; abstract/introduction and Secs. 0.2–0.6.
- **Support.** Direct evidence (abstract/HTML; not a theorem).
- **Confidence.** High for the statements; the correctness of the constructions is not verified here.
- **Interpretation (researcher).** This weakens a broad novelty claim that “Rule 110 computation on rings” is new, but it does not provide the formal ring-simulation theorem or any hardness result. A Round-8 ring lift must still prove the finite-time seam/padding lemma and give the mapping.

### B9. No published binary-`T` or SLP/compressed CA hardness theorem found
- **Claim.** No source was found classifying fixed-`T` CA prediction with `T` in binary for a fixed rule (PSPACE/EXPTIME-complete) or for SLP/grammar-compressed initial configurations. Search-level AI summaries claimed “binary time → EXPTIME-complete” without a primary citation; the primary literature checked gives only: unary Rule 110 P-complete (Neary–Woods Thm 1), finite CA orbit reachability PSPACE-complete (Sutner 1995, reported), asynchronous bounded unary time NP/coNP-complete (Dennunzio et al. Cor. 7), and coupled-automata binary-`T` PSPACE-complete (Buss–Papadimitriou–Tsitsiklis Thm 2). Direct simulation gives an EXPTIME upper bound for explicit `N,T` in binary.
- **Sources.** Neary–Woods; Sutner 1995; Dennunzio et al. 2015; Buss et al. 1990; searches.
- **Support.** Researcher inference from search + direct upper bounds.
- **Confidence.** Medium-high.
- **Interpretation (researcher).** The EXPTIME-completeness claim is not supported by any primary source read. A proof for Rule 110 would need an explicit reduction and an SLP encoding of the `O(t)`-length initial row.

### B10. Ring lift is an elementary finite-cone/padding argument (not a published theorem)
- **Claim.** Suppose a computation on the infinite line with a finitely supported initial row `x` is queried at cell `i` after `T` steps. Rule 110 (and any radius-1 CA) has a backwards dependency cone `[i-T, i+T]`. If the ring size `N > 2T + |supp(x)|` (or more generally the ring contains a contiguous zero-padded region so that `[i-T,i+T] mod N` maps injectively to an interval containing `supp(x)` and zeros), then the ring evolution is identical to the infinite-line evolution at `i` for `T` steps. For the periodic-ether compiler, the ring can alternatively be filled with an integer number of spatial periods of the left/right periodic blocks plus the central block with `O(T)` padding; seam alignment must respect the period.
- **Sources.** Derived from Cook 2009 periodic structure, Neary–Woods Lemma 3, and elementary locality; no primary source states a ring lift theorem.
- **Support.** Researcher inference.
- **Confidence.** High as a mathematical argument; not source-verified and not formally checked.
- **Interpretation (researcher).** This is the core of an H1/H110 ring lift: it is elementary and should not be presented as a deep theorem. What needs care is (i) the exact ring row (periodic wrap vs zeros), (ii) where the queried cell is, (iii) the target time, and (iv) that the ring size `N` is binary-polynomial in the reduction input (it is `O(t)`).

### B11. Neary–Woods reduction is plausibly SLP-compressible for binary `T`
- **Claim.** For binary `T`, the Neary–Woods initial row is `u^a` (left constant word, `a = O(T)`) + central block + `v^b` (program list, `b = O(T)`). An SLP of size `O(|u| + |v| + log T)` generates it, the ring size `N = O(T)` is binary-encodable, and the queried cell/time are polynomial in `T`. A reduction from bounded deterministic TM acceptance with binary time `T` (EXPTIME-complete) to the SLP-ring Rule 110 query would therefore be plausible.
- **Sources.** Inference from Neary–Woods Lemma 3, Cook 2009 Sec. 1.5, and standard SLP repetition encoding (`x_k = x_{k-1} x_{k-1}`).
- **Support.** Researcher inference (unpublished; not proved in this lane).
- **Confidence.** Medium.
- **Strongest objection.** The reduction's time `t'` and target cell `i` may be `O(T^2 log T)`; still polynomial in `T` so binary length `O(log T)`, but the exact arithmetic and the acceptance-detection cell/time must be written down and checked. Also the 3-stage Neary–Woods simulation and the Cook compiler's `M`-step counts must be shown computable in time poly in the input (binary `T`), which is plausible but not verified here.

### B12. Compressed CA hardness: no prior source
- **Claim.** No source found for SLP/grammar-compressed CA prediction upper/lower bounds or for a fixed-rule compressed-input reduction. The closest related results are compressed membership (FSA/DCFL), random-access lower bounds, and HashLife/self-composition (Round 5).
- **Sources.** Searches; Round-5 ledger.
- **Support.** Researcher inference from search.
- **Confidence.** Medium.

### B13. Structural classification context (not compressed prediction)
- **Claim.** Epperlein 2015 gives exactly 83 classes of the 256 ECA up to weak topological conjugacy; strong/block conjugacy is undecidable for general 1D CA (Kari–Jalonen, Thm 2, Cor. 1, Thm 4, Cor. 2); linear CA are not intrinsically universal (Goles et al. Cor. 3); no classification of ECA by compressed prediction complexity was found.
- **Sources.** Round-7 audit (R7-S13, R7-S14, R7-S22).
- **Support.** Direct/reported from Round 7.
- **Confidence.** High for quoted results; not re-audited this round.

### B14. Formalization scope (Track B)
- **Claim.** The Lean 4 project `novaspivack/rule110-lean` formalizes Cook's construction partially: ether physics and locality, C1/C2 readbacks, collision taxonomy, L=6 benchmark; the top operational theorem depends on **five named Cook §4 bridge axioms** and a supplied compilation witness; full unconditional Turing universality remains open; zero `sorry`. It also proves a finite NAND functional-completeness identity for Rule 110 over GF(7), explicitly not a universality theorem. No Lean/Coq/Isabelle formalization of Neary–Woods Theorem 1, the binary-`T`/SLP hardness, Lindgren–Nordahl, or the ring lift was found.
- **Sources.** https://github.com/novaspivack/rule110-lean (README; cloned); search.
- **Support.** Direct (README).
- **Confidence.** High for the repository status.

---

## Findings — Track C

### C1. Relational interfaces: Moore feedback, exact preservation and failure theorems
- **Claim.** Feedback composition is defined only when the interface is Moore with respect to the fed-back input. The EMSOFT 2009 paper proves: feedback is commutative (Theorem 6); feedback preserves well-formedness (Theorem 7); **feedback does not preserve well-formability** (Example 8; the TOPLAS version numbers this Example 9); connection preserves refinement (Theorem 12); **feedback preserves refinement provided both the original and refining interfaces are Moore** (Theorem 13); Mooreness is not preserved by refinement (Example 10); feedback preserves input-completeness (Theorem 19); for input-complete interfaces refinement is implication (Theorem 21).
- **Sources.** Tripakis–Benveniste–Pinello–Sangiovanni-Vincentelli, EMSOFT 2009, https://khoury.northeastern.edu/~stavros/papers/emsoft09.pdf ; TOPLAS 33(4) 2011, DOI 10.1145/1985342.1985345, https://www.khoury.northeastern.edu/~stavros/papers/acm-toplas.pdf .
- **Support.** Direct evidence (EMSOFT PDF).
- **Confidence.** High.
- **Interpretation (researcher).** Any Round-8 “arbitrary replacement under feedback” theorem must either require the replacement to be Moore/causal or use a semantics that handles fail/unknown (Preoteasa–Tripakis). The Moore hypothesis is not a technicality: Example 10 shows it can be lost under refinement.

### C2. Preoteasa–Tripakis: feedback for non-deterministic non-input-receptive systems, Isabelle formalized
- **Claim.** Using relations with `fail` (`•`) and `unknown` (`⊥`) and predicate/property transformers, instantaneous feedback is defined via a fixpoint-like exploration (Definition 2); for total monotonic functions it specializes to the least fixpoint `μ(f.x)` (Theorem 5); instantaneous feedback preserves refinement (Theorem 6 extended; Theorem 3 LICS); sufficient conditions (`mono`, `mono_fail`, `indep1`, `indep2`) make instantaneous feedback equal sequential feedback (Theorem 8); `AddDelay` and `DelayFeedback` preserve refinement (Theorem 14). All results are stated to be formalized in Isabelle/HOL (code at `http://rcrs.cs.aalto.fi`, LICS version `users.ics.aalto.fi/viorel/FeedbackIsabelle.zip`).
- **Sources.** LICS 2016 https://rcrs.gitlab.io/papers/lics2016.pdf ; arXiv:1510.06379v3 https://arxiv.org/abs/1510.06379 ; Definitions 2, Theorems 3–6, 8, 14–15 (extended numbering).
- **Support.** Direct evidence (both PDFs).
- **Confidence.** High for statements; the Isabelle proof was not re-run in this lane.
- **Interpretation (researcher).** This is the prior for feedback refinement preservation in the non-input-receptive setting. It has no observation map, no state-bit cost, and no minimal realization theorem. It is the natural semantic fallback if the Round-8 interface model allows blocking/illegal inputs.

### C3. Feedback refinement relations: partial observation (quantized state) + feedback with necessity
- **Claim.** For simple systems, an FRR `Q ⊆ X1×X2` satisfies (i) `U_{S2}(x2) ⊆ U_{S1}(x1)` and (ii) `u ∈ U_{S2}(x2) ⇒ Q(F1(x1,u)) ⊆ F2(x2,u)`. It is reflexive/transitive (Proposition V.3); feedback composition requires `S2` Moore and condition (Z); Theorem V.4 gives transfer of feedback composability and behavioral inclusion for the closed loops with the quantizer `Q`; Theorem V.5 proves **necessity** of the FRR conditions for behavioral inclusion under all compatible controllers; Theorem VI.3 gives controller refinement. Examples IV.1–IV.2 show alternating simulation is inadequate for symbolic/quantized state information and static-controller refinement.
- **Sources.** Reissig–Weber–Rungger, IEEE TAC DOI 10.1109/TAC.2016.2593947, arXiv:1503.03715v3; https://arxiv.org/pdf/1503.03715 . Definitions III.1–III.3, V.1–V.2; Proposition V.3; Theorems V.4, V.5, VI.3; Examples IV.1–IV.2.
- **Support.** Direct evidence (full PDF).
- **Confidence.** High.
- **Interpretation (researcher).** This is the closest prior to a “partial observation + feedback realization” theorem: it has partial observation via the quantizer `Q`, feedback composition, composition/refinement theorems, and a converse. It is not a cost/state-count theorem and does not have an explicit interface-table bit accounting. Any Round-8 general theorem must be positioned as extending beyond FRR or it will be a repackaging.

### C4. Interface automata: no feedback operator, no must-inputs/fairness/time
- **Claim.** Interface automata are not input-enabled (illegal inputs), compose by synchronizing shared output/input actions and interleaving the rest, have an associative composition (Theorem 1), alternating-simulation refinement (Theorem 3), and refinement checking is PTIME-complete (Theorem 5); they cannot express must-inputs, fairness or real time. No feedback composition operator is defined in the 2001 paper.
- **Sources.** de Alfaro–Henzinger, FSE 2001, https://www.csd.uoc.gr/~hy565/docs/pdfs/papers/interface_automata.pdf (Round-7 direct audit).
- **Support.** Direct (Round 7).
- **Confidence.** High.
- **Interpretation (researcher).** A clock-free interface model built directly on interface automata inherits the “no must-inputs/fairness/time” restriction; if the Round-8 protocol needs obligations, reactive modules/I/O automata/Preoteasa–Tripakis fail-unknown semantics are needed.

### C5. Partial observation: determinization, minimization and hardness
- **Claim.** For a finite-state system with observable/unobservable events, the observer/information state is a subset of states consistent with the observation history; there can be up to `2^n` reachable subsets. If one only preserves the observed language, the minimal quotient is the standard DFA minimization of the observed trace language (Myhill–Nerode). If one preserves richer information-state/controller properties (diagnosability, opacity, control), merging subsets requires stronger conditions and minimum supervisor/cover problems are NP-hard (Su–Wonham 2004; Paull–Unger 1959/Pfleeger 1973/Garey–Johnson AL7 for don't-care; recent partial-observation supervisor-reduction NP-hardness reported).
- **Sources.** Standard DES observer (search-level; e.g. Xiang Yin book chapter); Su–Wonham 2004; Round 3/4 ledgers; search results for 2014/2019 Automatica papers.
- **Support.** Direct for Su–Wonham from Round 4; reported for the observer facts; researcher inference for the synthesis.
- **Confidence.** High for the structural facts; medium for the exact recent references.
- **Interpretation (researcher).** “Quotient vs arbitrary replacement” under partial observation splits exactly into: quotient by observed behavior (Myhill–Nerode, unique minimal DFA up to isomorphism) vs replacement preserving only a declared observation/interface signature with don't-care or richer state information (non-transitive compatibility, non-unique minima, NP-hard). The Round-8 theorem must say which one is used.

### C6. Stochastic / partial-observation transducers: Hankel rank vs true HMM
- **Claim.** For a weighted automaton/series over a field, the minimal linear representation dimension equals the rank of the Hankel matrix `H(u,v)=f(uv)` (Schützenberger/Carlyle–Paz/Fliess; CSLib Lean formalization). For HMMs: a **quasi-HMM** realization of order `k` is `(k,u,v,A(j))` with `P(y_1^N)=u^T A(l1)...A(lN)v` and normalization conditions; two quasi-HMMs of minimal order are related by a full-rank change of basis; the minimal order is the Hankel rank; the generic window size for exact recovery is `N = 2n+1` with `n > 8 d log_d(k)` (Theorem 1 of Huang et al.). A true (nonnegative, column-stochastic) HMM realization is a subset and may require a larger dimension; positive realization has extra constraints (nonnegative rank lower bound). Worst-case window can be as large as `k`. Verifying whether a process (recursively specified) has a finite-order quasi-HMM realization is undecidable (Sontag 1975 Theorem 1.2, cited in Huang et al.). State minimization of probabilistic automata is decidable in EXPSPACE (Mateus–Qiu–Li 2012, upper bound); threshold emptiness is undecidable (Paz); equivalence is polynomial-time (Tzeng).
- **Sources.** Huang et al. arXiv:1411.3698v2 Definitions 1–3, Lemma 1, Theorem 1; Sontag 1975 JCSS 11:375–381 Theorems 1.2, 2.5, https://sontaglab.org/FTPDIR/rat-dec.pdf ; CSLib Hankel page; Mateus–Qiu–Li 2012 Inf. Comput. 218:36–53 (abstract reported); Carlyle–Paz 1971; Fliess 1974; Anderson 1999; Vidyasagar 2011 (reported).
- **Support.** Direct for Huang et al., Sontag, CSLib; reported for the others.
- **Confidence.** High for Huang/Sontag/CSLib; medium-high for the probabilistic-automata results.
- **Interpretation (researcher).** Any Round-8 stochastic partial-observation realization theorem must specify whether “realization” means linear/quasi (Hankel rank) or nonnegative/stochastic (strictly harder, potentially larger, with undecidability only for recursive specifications). Claiming minimal stochastic realization = Hankel rank would be false without the quasi-HMM qualifier.

### C7. Causal states and statistical complexity are not state-count minimization
- **Claim.** Causal states (Shalizi–Crutchfield) minimize statistical complexity `H[R]` relative to the full future law, not the number of states; finite-horizon deterministic analog is Myhill–Nerode backward signatures.
- **Sources.** arXiv:cond-mat/9907176v2; Round-3 ledger.
- **Support.** Direct in Round 3; reused.
- **Confidence.** High.

### C8. Clock cost: `Q ↦ T × Q` is standard state augmentation
- **Claim.** For a time-varying system with time set `T` and state `Q`, replacing `Q` by `T × Q` gives an equivalent time-invariant system (Kokar–Baclawski Sec. 2.3), with the caveat that it reduces modeling power; for finite `T`, this costs at most `ceil(log2 T)` state bits. No source states `b_stat ≤ b_free + ceil(log2 T)` as a realization-cost theorem.
- **Sources.** Kokar–Baclawski 2000, https://www.ccs.neu.edu/home/kenb/pub/2000/04/public.pdf (Round-7 direct audit); Round-6 internal result.
- **Support.** Direct for `Q ↦ T×Q`; researcher inference for the bit bound.
- **Confidence.** High for the quotes; medium for the exact interface/accounting claim.
- **Interpretation (researcher).** The `ceil(log2 T)` inequality itself is not new; the Round-8 novelty must be the exact interface/observation/feedback cost model and tight witnesses, not the augmentation.

### C9. No prior exact clock-free partial-observation/feedback contextual realization cost theorem found
- **Claim.** No source was found defining a time-invariant interactive transducer over a declared interface/protocol with an explicit observation map, feedback, and a minimum realization cost that charges state/program/interface/clock bits; and no source states a quotient-vs-arbitrary-replacement theorem with those exact scope parameters. The closest prior is FRR (behavioral refinement) plus relational interfaces (feedback semantics) plus Myhill–Nerode/observer minimization (state quotient) plus Kokar–Baclawski (clock augmentation).
- **Sources.** Searches; R8C-S01–S04, R8C-S08; Round-7 R7-U01.
- **Support.** Researcher inference from search.
- **Confidence.** Medium (search-based; dense literature).
- **Interpretation (researcher).** The defensible novel contribution is narrow: the exact interface-indexed cost theorem with partial observation and feedback, the quotient-vs-arbitrary taxonomy, tight finite witnesses, and Lean formalization. General feedback compositionality/refinement preservation is prior (Tripakis et al.; Preoteasa–Tripakis; Reissig et al.).

### C10. Formalization scope (Track C)
- **Claim.** Preoteasa–Tripakis feedback results are formalized in Isabelle/HOL (claimed in the paper). CSLib formalizes Fliess/Hankel minimal linear realization in Lean; Mathlib has Myhill–Nerode. No Lean formalization of interface automata, relational interfaces, FRRs, observer/powerset minimization, or a clock/interface cost theorem was found.
- **Sources.** R8C-S02, R8A-S08, R8C-S11; searches.
- **Support.** Direct (paper claims; CSLib page); search-based for absence.
- **Confidence.** High for Isabelle claim; medium for absence.

---

## Contradictions

1. **Binary-time CA prediction “EXPTIME-complete” vs primary unary result.** Search-level summaries asserted Rule 110 prediction with binary `T` is EXPTIME-complete (citing a proceedings page and a compendium). The primary sources read (Neary–Woods Definition 1/Theorem 1) state P-completeness only with `t` in **unary**; no primary binary-`T` CA theorem was found. Treat the EXPTIME claim as unsupported; the direct simulation gives only an EXPTIME upper bound.
2. **“Rule 110 requires a periodic background” vs “bounded initial configuration”.** Lindgren–Nordahl (1990) say binary `r=1` cannot be computation universal from a quiescent finite seed and that Rule 110 needs a periodic background; Neary–Woods (2006) use a bounded initial configuration. Not a contradiction: Neary–Woods' block has size `O(t)` (grows with the time bound); universality from a fixed finite seed for unbounded time is a different requirement. Record the clarification.
3. **Moore majority-vote dimension.** Moore's 1997 abstract says “three or more dimensions”; Neary–Woods p. 2 says `d > 3`. Prefer the abstract's wording; do not rely on either for 1D claims.
4. **Ollinger “verification problem” vs prediction.** Ollinger 2009 Theorem 10 (and reportedly Ollinger–Richard 2011 Theorem 12) is P-completeness of a different “verification problem”, not bounded-time single-cell prediction. Do not cite as binary-`T`/compressed hardness.
5. **Theorem/example numbering across versions.** Tripakis et al.: EMSOFT 2009 Example 8 vs TOPLAS 2011 Example 9 (well-formability); Preoteasa–Tripakis: LICS 2016 Theorem 3 vs arXiv:1510.06379v3 Theorem 6 (refinement preservation); Ollinger 2009 Theorem 10 vs Ollinger–Richard 2011 Theorem 12 (reported). Cite the version.
6. **Allouche et al.: “linear CA is always automatic”.** False in general: Theorem 1 has `chi >= 2` non-automatic cases for composite `m`; automaticity for every `k` only when `R mod p` is a monomial for all `p|m`. Over GF(2) the coefficient sequence is 2-automatic (prime field), but that is a special case.
7. **Alternating simulation as partial-observation refinement.** Reissig–Weber–Rungger Examples IV.1–IV.2 show alternating simulation is inadequate when the controller sees only quantized (partial) state or must be static; FRR imposes `u1 = u2` and every-successor conditions. Any Round-8 claim that alternating simulation suffices must address these counterexamples.
8. **`source_check` unclear status vs manual verification.** Tool returned confidence 0.30 for four batches; passages retrieved and manually checked. No substantive contradiction found.

---

## Missing evidence

1. **No published SLP/grammar-compressed CA prediction theorem** (upper or lower bound) for any fixed additive/affine rule (or any rule), and no prior treatment of a periodic ring with `N` in binary under an SLP initial row.
2. **No proof of a lower bound** matching the `2^{popcount(T)}` Frobenius support; the support count is not a query lower bound. The ring folding `d mod N` and its automaton-size/complexity are unanalyzed in the sources.
3. **No published binary-`T` (or SLP) CA prediction completeness theorem** for Rule 110 or any fixed binary radius-1 rule; no EXPTIME-hardness proof found. The nearest published binary-`T`-like result is Buss–Papadimitriou–Tsitsiklis's coupled-automata `STATE PREDICTION-R` PSPACE-completeness (different model).
4. **No published ring-simulation lift theorem** for Rule 110/Neary–Woods; no formal "H1/H110" construction or theorem in the literature; only informal ring-collider constructions (Martínez et al. 2016) and the elementary padding argument.
5. **No exact clock-free interface/protocol realization cost theorem with partial observation and feedback**, and no source stating the `ceil(log2 T)` inequality as a realization-cost theorem (only `Q ↦ T×Q` augmentation).
6. **No characterization of minimal stochastic/partial-observation realization** under feedback and observations (only quasi-HMM/Hankel rank, generic window sizes, worst-case examples, and undecidability for recursive descriptions).
7. **No theorem number for Rule 110 universality in Cook 2004** (unnumbered main result); no intrinsic universality proof for Rule 110 found (Ollinger 2009 Open Problem 8; no later proof found).
8. **Formalization gaps:** no Lean formalization found for automaticity of CA spacetime, SLP-CA queries, Neary–Woods Theorem 1, binary-`T`/SLP hardness, ring lifts, interface automata, FRRs, or the clock-cost theorem. Existing: Isabelle/HOL Preoteasa–Tripakis feedback; CSLib Lean Fliess/Hankel; Mathlib Myhill–Nerode; partial Lean rule110-lean with five Cook axioms.
9. **Fetch/reporting gaps:** Ollinger–Richard 2011 PDF; Mateus–Qiu–Li 2012; Sutner 1995; Carlyle–Paz 1971; Vidyasagar 2011; Anderson 1999; Greenlaw–Hoover–Ruzzo 1995; Salon 1987; Ollinger 2002; Bille et al. journal; Lohrey survey; Epperlein published chapter; Kari 2005. These are marked Reported where used.

---

## Strongest objections

**Track A**
1. **The ingredients are prior and the term count is not a lower bound.** Frobenius/Lucas expansion, automaticity of the kernel, SLP random access and compressed-membership hardness all exist. A claim of “Θ(T) support” is only a property of the linear form; a dyadic-block/monoid/transducer summary could compute the parity without touching each term. Without either an algorithm or a genuine reduction, Track A has no theorem.
2. **Ring vs line.** Automaticity theorems are for half-lines/infinite lines with fixed or automatic initial conditions. Folding modulo `N` (with `N` binary) can require `O(N)` states, destroying `poly(g)`. Any claim must state the boundary and encoding.
3. **SLP query model ambiguity.** The model must fix: `N` in binary; SLP size convention; whether the ring word is cyclic; whether `i ± T` wraps; whether the answer is a bit or a field element; what counts as a query. Different choices change the problem.
4. **P-completeness of FSA acceptance is not a CA lower bound.** A reduction from SLP→FSA acceptance to a CA single-cell query is not automatic; FSA acceptance is nonlinear in the word, while fixed additive CA queries are linear in the row.

**Track B**
1. **Unary vs binary time.** Neary–Woods prove unary P-completeness. Binary `T` changes the problem (simulation is exponential-time); no published hardness; the natural reduction must output an SLP of the `O(t)`-length initial row and handle binary arithmetic. Online EXPTIME claims are unsupported.
2. **Periodic background / quiescent seed.** Cook's construction and Rule 110's universality rely on the ether; Lindgren–Nordahl state a quiescent finite seed cannot give binary radius-1 universality. Neary–Woods' bounded config is `O(t)`-sized, not fixed. Any ring lift must use the finite block (or repeated periodic block) and prove a finite-time seam lemma.
3. **Intrinsic universality is missing for Rule 110.** Ollinger 2009 Open Problem 8; Ollinger’s “verification problem” P-completeness is a different problem. Do not use IU-based reductions for binary radius-1; q-ary 4-state IU alternatives give a different theorem.
4. **Ring size and wrap.** A fixed ring is eventually periodic and cannot compute for unbounded time; for bounded time, `N` must exceed `|supp| + 2T` (or wrap periods correctly). A ring lift must state `N` as a function of the input (binary) and prove that the queried cone does not cross the seam or wraps harmlessly through zeros.
5. **Reduction cost for SLP.** The Neary–Woods row is repeated words; an SLP of size `O(poly(input)+log T)` exists, but the reduction must also compute the target cell/time, the acceptance readout, and the Cook `v`/appendant phases within polynomial time in binary `T`. Not verified here.

**Track C**
1. **FRR and relational interfaces already cover much of the ground.** Reissig–Weber–Rungger has partial observation (quantizer), feedback composition, behavioral inclusion and necessity; Tripakis et al. has Moore feedback, well-formedness and refinement preservation; Preoteasa–Tripakis has fail/unknown refinement-preserving feedback, Isabelle-formalized. Novelty must be the cost/state-count/interface accounting and exact quotient-vs-replacement scope, not general feedback compositionality.
2. **Feedback replacement is not arbitrary.** Feedback preserves refinement only if the original and replacement are Moore w.r.t. the fed-back input (Tripakis Thm 13); Mooreness is not preserved by refinement (Ex 10); feedback does not preserve well-formability (Ex 8/9). A theorem claiming arbitrary replacement under feedback would be false.
3. **Partial observation breaks quotient minimality.** Preserving only observed language gives Myhill–Nerode, but preserving information state/control properties needs subset states (exponential) and minimum-cover/supervisor problems are NP-hard (Su–Wonham; don't-care covers). State minimization is not unique under don't-care/partial observation.
4. **Stochastic realization ≠ Hankel rank.** Hankel rank gives quasi-HMM/linear realizations; nonnegative stochastic realizations may be larger and harder; Sontag's undecidability applies to recursive specifications, not finite-HMM inputs. Do not overclaim.
5. **Clock-free models can collapse.** A time-invariant Mealy/transducer still consumes an input symbol per step; without an explicit stalling/quiescence/event semantics the “clock-free” comparison can be vacuous. The `Q ↦ T×Q` cost is standard; the interface/observation/feedback cost accounting is the only possible novelty.
6. **Formalization competition.** Isabelle formalization of feedback already exists (Preoteasa–Tripakis); a new Lean theorem must either formalize a genuinely new cost/quotient statement or be positioned as a Lean recreation, not a new formalization advance.

---

## Novelty verdict

**Established prior art (must be cited, not claimed):**
- Additive CA algebra: periodic-ring dipolynomial theory, Rule 90 expansion and periods/reachability (Martin–Odlyzko–Wolfram 1984); automaticity classification for linear CA modulo `m` (Allouche et al. 1997, Theorem 1, Lemmas 1–2, Corollaries 1–2); constructive automaticity from automatic initial conditions on `F_p^Z` (Rowland–Yassawi 2020, Theorem 3.5, Corollary 3.15; Christol/Salon Theorem 3.1).
- Fast prediction of structured nonlinear CAs: quasidirect products, solvable/nilpotent group CAs in `ACC^1`/`ACC^0` (Moore–Pnin 1998, Theorems 1–4, Conjecture).
- SLP/compressed evaluation: random access `O(log N)` (Bille et al.); fixed FSA acceptance PTIME-complete (Markey–Schnoebelen Thm 2); fixed DCFL compressed membership PSPACE-complete (Lohrey Cor. 6.7); cell-probe random-access lower bounds (Chen–Verbin–Yu); regular transducers compatible / polyregular not (Bojańczyk–Lohrey ICALP 2026, Thms 6, 10, Lemma 13); Fliess/Hankel minimal linear realization (Fliess 1974; CSLib Lean).
- Rule 110: weak universality with periodic background (Cook 2004, unnumbered); explicit periodic left/right compiler (Cook 2009, Secs. 1.2–1.5); unary-`t` P-completeness with bounded `O(t)` config (Neary–Woods 2006, Def. 1, Thm 1, Lemmas 1–3); q-ary radius-1 universal CAs (Smith 1971; Lindgren–Nordahl 1990; Ollinger 2002; Ollinger–Richard 4-state IU); quiescent-background binary radius-1 impossibility (Lindgren–Nordahl 1990); majority-vote P-completeness in `d >= 3` (Moore 1997); verification-problem P-completeness for IU CAs (Ollinger 2009 Thm 10 / Ollinger–Richard 2011 Thm 12 reported); Rule 110 computation on rings with periodic boundaries (Martínez et al. 2016, informal).
- CA complexity distinctions: orbit reachability PSPACE-complete (Sutner 1995); asynchronous reachability/bounded NP/coNP (Dennunzio et al. 2015); coupled-automata binary-`T` PSPACE-complete (Buss et al. 1990); linear CA not IU (Goles et al. 2011); ECA weak conjugacy 83 classes (Epperlein 2015); strong/block conjugacy undecidable (Kari–Jalonen).
- Feedback/partial observation: relational interfaces and Moore feedback theorems (Tripakis et al. 2009/2011); feedback refinement relations with necessity and quantized observation (Reissig–Weber–Rungger 2017, Def V.2, Thms V.4–V.5, Examples IV.1–IV.2); fail/unknown feedback and Isabelle formalization (Preoteasa–Tripakis LICS 2016/extended); interface automata limits (de Alfaro–Henzinger 2001); observer/subset construction and NP-hard supervisor/cover minimization (Su–Wonham 2004 etc.).
- Stochastic realization: Hankel-rank minimal quasi-HMM/linear realization (Fliess/Carlyle–Paz/Schützenberger; Huang et al. 2015); undecidability of finite rank for recursive probabilistic functions (Sontag 1975 Thm 1.2/2.5); generic `O(log_d k)` window (Huang et al. 2015 Thm 1); probabilistic automata minimization EXPSPACE (Mateus–Qiu–Li 2012, reported); threshold emptiness undecidable (Paz); equivalence poly-time (Tzeng).
- Clock cost: `Q ↦ T×Q` augmentation (Kokar–Baclawski 2000); global time as a semantic primitive in synchronous models (Round 7).

**Plausibly new (narrow; search-based, not proof):**
1. **Track A:** the SLP-compressed additive/affine CA single-cell query problem with fixed rule, binary `N`/`T`, and ring boundary; a poly(`g, log N, log T`) algorithm for any nontrivial additive/affine family; or a matching query lower bound/reduction. The Frobenius/automaticity ingredients themselves are prior.
2. **Track A:** an exact ring-folding analysis of the automatic kernel when `N` is arbitrary (not a power of the base), and a finite exact validation of any algorithm against brute force on grammar-compressed rows.
3. **Track B:** an explicit ring-simulation lift of the Cook/Neary–Woods finite-block computation with a proved finite-time seam/padding lemma and exact row/index/time mapping. The padding idea is elementary and informally anticipated by ring-collider work; the formal lift with explicit hypotheses is not found.
4. **Track B:** a binary-`T` (+SLP) hardness theorem for Rule 110 via an SLP encoding of the `O(t)`-length repeated-word initial row (or a comparable theorem for another nonlinear CA / q-ary fixed rule). No published theorem found; requires an explicit reduction and proof of target readout.
5. **Track C:** an exact interface-indexed contextual realization theorem with partial observation and feedback, a quotient-vs-arbitrary-replacement taxonomy, and a cost model charging state/program/interface/clock bits; plus finite witnesses where clock-free/interface cost differs from free-clock cost.
6. **Track C (stochastic):** a precise realization theorem for partial-observation stochastic transducers distinguishing linear/quasi (Hankel rank) from nonnegative/stochastic realization, with feedback/composition semantics; any claim must respect Sontag's undecidability and the nonnegative-rank/positive-realization gaps.
7. **All tracks:** Lean formalization of the narrow new core (not of prior theorems that already have Isabelle/CSLib formalizations), plus exact finite validation.

---

## Sources (kept/rejected summary; full ledger in `sources/round8_sources.md`)

**Kept (Track A):**
- [Allouche et al., Automaticity of double sequences… (TCS 1997)](https://webusers.imj-prg.fr/~jean-paul.allouche/ahpps97.pdf) — Theorem 1, Lemmas 1–2, Corollaries 1–2; complete automaticity classification for one-sided linear CA modulo `m`; scope limits.
- [Rowland–Yassawi, Automaticity and invariant measures… (2020)](https://arxiv.org/abs/1811.01256) — Theorem 3.1/3.4/3.5, Corollary 3.15; constructive automatic spacetime from automatic initial conditions on `F_p^Z`.
- [Martin–Odlyzko–Wolfram (1984)](https://www-users.cse.umn.edu/~odlyzko/doc/arch/cellular.automata.pdf) — Eq. 3.3 and periodic-ring theory (Round-7 verified).
- [Moore–Pnin (1998)](https://arxiv.org/abs/patt-sol/9701008) — Theorems 1–4, Conjecture; structural fast prediction for quasidirect/solvable/nilpotent CAs.
- [Bojańczyk–Lohrey, Transducers on Compressed Strings (ICALP 2026)](https://drops.dagstuhl.de/storage/00lipics/lipics-vol374-icalp2026/html/LIPIcs.ICALP.2026.170/LIPIcs.ICALP.2026.170.html) — Thms 6, 10, Lemma 13; SLP-compatibility of regular functions.
- [Markey–Schnoebelen (2004)](https://lsv.ens-paris-saclay.fr/Publis/PAPERS/PDF/MarSch-IPL2004.pdf), [Lohrey (2006)](https://epubs.siam.org/doi/abs/10.1137/S0097539704445950), [Chen–Verbin–Yu (2012)](https://arxiv.org/pdf/1203.1080) — compressed-query baselines.
- [CSLib Hankel/Fliess Lean docs](https://www.cslib.io/cslib-frontier/CslibFrontier/Computability/Automata/Weighted/Hankel.html) — formalization scope.

**Kept (Track B):**
- [Neary–Woods, P-completeness of Rule 110 (2006)](https://dna.hamilton.ie/assets/dw/NearyWoodsBCRI-04-06.pdf) — Def. 1, Thm 1, Lemmas 1–3, footnote 3; unary time + bounded `O(t)` config.
- [Cook, Universality in ECA (2004)](https://content.wolfram.com/sites/13/2023/02/15-1-1.pdf) — unnumbered weak universality; periodic background (Round-7 verified).
- [Cook, A Concrete View of Rule 110 Computation (2009)](https://arxiv.org/abs/0906.3248) — periodic left/right compiler; `v` formula; polynomial simulation.
- [Lindgren–Nordahl (1990)](https://wpmedia.wolfram.com/sites/13/2018/02/04-3-4.pdf) — 7-state/4-state universality; quiescent-background binary impossibility; Rule 110 requires periodic background.
- [Albert–Čulík (1987)](https://content.wolfram.com/sites/13/2018/02/01-1-1.pdf) — 14-state universal CA.
- [Ollinger, Intrinsically Universal Cellular Automata (EPTCS 2009)](https://arxiv.org/pdf/0906.3213) — Thm 6 (4-state IU), Thm 7 (Cook), Open Problem 8, Thm 10 (verification problem definition), Thm 11.
- [Moore, Majority-vote CA (1997)](https://arxiv.org/abs/cond-mat/9701118) — P-complete in `d >= 3`.
- [Martínez et al., CA Collider Rule 110 (2016)](https://arxiv.org/abs/1609.05240) — informal Rule 110 computation on rings.
- [rule110-lean](https://github.com/novaspivack/rule110-lean) — partial Lean 4 formalization; 5 Cook axioms; universality open.
- Round-7 verified: Sutner 1995, Dennunzio et al. 2015, Buss et al. 1990, Goles et al. 2011, Epperlein 2015, Kari–Jalonen 2019.

**Kept (Track C):**
- [Tripakis et al., On Relational Interfaces (EMSOFT 2009)](https://khoury.northeastern.edu/~stavros/papers/emsoft09.pdf) / TOPLAS 2011 — Defs 11–12, Thms 6, 7, 12, 13, 19, 21, Ex 8/10.
- [Preoteasa–Tripakis, LICS 2016](https://rcrs.gitlab.io/papers/lics2016.pdf) / [arXiv:1510.06379v3](https://arxiv.org/abs/1510.06379) — Def 2, Thms 3–6, 8, 14–15; Isabelle formalization.
- [Reissig–Weber–Rungger (2017)](https://arxiv.org/abs/1503.03715) — Def III.1–III.3, V.1–V.2, Prop V.3, Thms V.4–V.5, VI.3, Examples IV.1–IV.2.
- [de Alfaro–Henzinger, Interface Automata (2001)](https://www.csd.uoc.gr/~hy565/docs/pdfs/papers/interface_automata.pdf) — Defs 1–14, Thms 1–5; no feedback operator/no must-inputs (Round-7 verified).
- [Huang–Ge–Kakade–Dahleh, Minimal Realization Problems for HMMs (arXiv:1411.3698v2)](https://arxiv.org/abs/1411.3698) — Defs 1–3, Lemma 1, Thm 1; undecidability note.
- [Sontag, On Some Questions of Rationality and Decidability (1975)](https://sontaglab.org/FTPDIR/rat-dec.pdf) — Thms 1.2, 2.5.
- [CSLib Hankel/Fliess Lean docs](https://www.cslib.io/cslib-frontier/CslibFrontier/Computability/Automata/Weighted/Hankel.html) — Fliess minimal realization formalized.
- Round-7 verified: Lynch–Tuttle 1989, Alur–Henzinger 1998/1999, Winskel 1983, Lee–Sangiovanni-Vincentelli 1996, Kokar–Baclawski 2000, Benveniste et al. 2003, Lamport 1978, Shalizi–Crutchfield.

**Rejected/deprioritized:**
- Search-engine AI summaries claiming binary-`T` Rule 110 prediction is EXPTIME-complete (no primary source; contradicted by unary statement of Neary–Woods).
- Search summary claiming “interface automata composition is non-associative” (contradicted by de Alfaro–Henzinger Thm 1; later disputes concern refinement compositionality, not associativity).
- Search summary that “Ollinger–Richard Theorem 12 verification” is a prediction/hardness theorem for the target problem (different decision problem; version numbering).
- “Rule 110 is universal” statements omitting the periodic background and unary-time qualifiers.
- Generic CA classification web pages, Wolfram class summaries, HashLife/self-composition papers (already audited in Round 5; context only).
- Ollinger–Richard 2011 PDF (fetch failed; use Ollinger 2009 EPTCS direct statements and flag 2011 numbering as reported).
- Mateus–Qiu–Li 2012 full text (HTTP 403; abstract-level reported).
- Sutner 1995, Carlyle–Paz 1971, Vidyasagar 2011, Anderson 1999, Greenlaw–Hoover–Ruzzo 1995, Salon 1987, Ollinger 2002, Bille et al. journal, Lohrey survey, Epperlein published chapter, Kari 2005 (not fetched; flagged).

---

## Next steps

1. **Track A (decisive experiment/theory):** decide the ring vs infinite-line model; for the infinite-line zero-background case, test whether the Frobenius sum against an SLP can be computed by a dyadic-block summary (split the word into aligned power-of-two blocks; for each block accumulate the DFA state transition of the automatic kernel), which would give a poly(`g, log N, log T`) algorithm. If that fails, look for a reduction from a compressed-query problem (fixed FSA acceptance or parity over an automatic set) to the ring case. Do not claim a lower bound from the `2^{popcount(T)}` count.
2. **Track A:** check the exact effect of `mod N` folding on the automatic kernel; try to construct a small SLP/ring instance where the folded kernel needs `Ω(N)` DFA states, and test whether the single-cell query can encode a hard compressed-language problem. Record boundary/encoding assumptions precisely.
3. **Track B:** write the explicit ring lift for the Neary–Woods/Cook construction: choose `N = |block| + 2T` (or a multiple of the spatial periods with padding), prove the finite-cone agreement lemma, and state the exact SLP of size `O(poly(input)+log T)` for the repeated left/right blocks and central block. Then check the target-cell/time/readout mapping for a binary-`T` reduction from bounded deterministic halting.
4. **Track B:** verify whether the Neary–Woods initial row (after truncating Cook's infinite periodic sides to `O(T)` repeats) remains a valid initial segment with zeros beyond; compare against Cook 2009 Sec. 1.5's assumptions on rejected appendants. If the seam needs a zero-padded gap, quantify it.
5. **Track B:** decide whether to prove a binary-`T`/SLP hardness theorem for Rule 110 (EXPTIME) or for a fixed q-ary intrinsically universal rule (possibly easier, different theorem). Record the exact class/hypotheses and the reduction's uniformity.
6. **Track C:** write the exact clock-free interface realization definition with observation map, blocking/quiescence, feedback, initial states and cost; state whether feedback requires Moore/causal conditions or uses fail/unknown semantics. Position it directly against FRR Definition V.2/Theorem V.5 and Tripakis Theorem 13/Example 10; the theorem must add the cost/quotient-vs-replacement layer or it is a repackaging.
7. **Track C:** decide the stochastic version: quasi-HMM/Hankel rank vs nonnegative HMM realization; if claiming minimal stochastic realization, produce a counterexample to Hankel-rank minimality or restrict to quasi-HMM. Check whether Sontag Thm 1.2 applies to the input model.
8. **Formalization:** keep Lean narrow. Candidate targets: the clock/interface cost inequality or the finite witness separation (not the whole feedback theory, which is Isabelle-formalized), and/or a finite ring-lift seam lemma. Check CSLib/Mathlib before duplicating Fliess/Myhill–Nerode.

---

## Residual risks

- **Search-based novelty.** No exact prior was found for SLP-compressed additive CA prediction, binary-`T`/SLP Rule 110 hardness, or the clock-free partial-observation/feedback cost theorem; the literature is dense and technical reports/theses may contain closer results.
- **Primary-source gaps.** Ollinger–Richard 2011, Mateus–Qiu–Li 2012, Sutner 1995, Carlyle–Paz 1971, Vidyasagar 2011, Anderson 1999, Greenlaw–Hoover–Ruzzo 1995, Salon 1987, Ollinger 2002, Bille et al. journal, Lohrey survey, Epperlein published chapter, Kari 2005 were not fetched; numbering/statements marked Reported are not independently verified.
- **Tool limitations.** Four `source_check` batches returned unclear (0.30); direct PDF fetches failed for two sources; the Round-7/7B internal reports were not available in `sources/` for re-inspection.
- **Definition sensitivity.** Binary vs unary time; ring vs infinite line; zero vs periodic background; SLP size convention; fixed vs input rule; partial observation semantics (quantizer vs subset observer vs don't-care); Moore vs non-Moore feedback; quasi-HMM vs HMM. Mixing them can make a theorem vacuous or false.
- **Complexity-model hazards.** `Θ(T)` support is not a lower bound; P-completeness of unary prediction is not binary-`T` hardness; P-completeness of FSA acceptance on SLP is not a CA lower bound; FRR behavioral inclusion is not a state-cost theorem.
- **Formalization status.** Isabelle feedback formalization exists (Preoteasa–Tripakis); CSLib has Fliess/Hankel; no Lean CA/interface/cost formalization found; rule110-lean is partial and depends on five Cook axioms.
