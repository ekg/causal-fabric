# H4 — Non-identifiability and exact equivalence: different causal geometries realizing the same computation

*Independent Wave 1 investigation, Computation as Spacetime program. Read `DIRECTION.md` and `COMPUTATION_AS_SPACETIME_PROGRAM.md` in full; no prior internal dialectic or round notes were consulted. External claims below were checked against the primary sources listed in §6.*

## 1. Orientation

**Governing question (`DIRECTION.md`).** What properties must a causal fabric possess for coherent, extended, generative computation to exist within it? The inverse question is equally part of the charter: given local computational relationships, which global spacetime structures are compatible, and which are inevitable?

**This lane (H4).** Fix a computation and ask which causal geometries realize it exactly. Two conflicting pictures frame the investigation:

1. *Geometry-constrained*: coherent extended computation forces nontrivial causal order, locality, dimensionality or connectivity.
2. *Behaviour-underdetermined*: extensional behaviour alone has large fibres containing non-isomorphic causal fabrics; apparent geometry is a gauge/representation or hidden-synchronization artefact.

Both can be correct at different observation levels. Progress here is a precise observation-indexed equivalence theory, exact witnesses on both sides, and a characterization of what geometry is recoverable—not a count of examples. Failure is silently equating input–output behaviour, interleaving traces, and causal realization, or claiming forced geometry without specifying the observer and resource assumptions.

## 2. Definitions and the kernel criterion

A **finite causal fabric** (declared finite/acyclic specialization) is \(F=(E,\prec,\ell)\): a finite event set, a strict partial order \(\prec\) (causal order), and a map \(\ell\) assigning local rules/ports/inputs to events. **Geometry** \(G(F)\) is at least the label-preserving isomorphism class of \((E,\prec,\ell)\), or a derived invariant: event count \(|E|\), height/depth (longest chain), width (largest antichain), causal distance, cover relation, covering/fibration class, or a graph's size/girth/diameter. No global clock, foliation or slice is assumed; \(\prec\) is the only temporal structure.

An **observation/computation semantics** is a map \(\mathrm{Obs}:\mathsf{Fab}\to\mathsf{Obs}\). Two fabrics are **observationally/computationally equivalent** iff \(\mathrm{Obs}(F)=\mathrm{Obs}(F')\). **Gauge equivalence** is isomorphism \(F\cong F'\) (possibly modulo explicitly stated redundant events). Exact **non-identifiability** occurs when \(\mathrm{Obs}(F)=\mathrm{Obs}(F')\) but \(F\not\cong F'\).

**Proposition 1 (kernel criterion).** A geometric functional \(G\) is recoverable from \(\mathrm{Obs}\) on a class \(\mathsf F\) iff
\[
\ker(\mathrm{Obs})\subseteq\ker(G),\qquad\text{i.e.}\qquad
\mathrm{Obs}(F)=\mathrm{Obs}(F')\Rightarrow G(F)=G(F')\ \ (\forall F,F'\in\mathsf F).
\]
Equivalently there exists \(\gamma:\mathrm{im}(\mathrm{Obs})\to\mathsf G\) with \(G=\gamma\circ\mathrm{Obs}\). Recoverability is *sharp* iff the fibres of \(\mathrm{Obs}\) are exactly the gauge classes. *Proof:* immediate from the definition of kernel; conversely define \(\gamma(\mathrm{Obs}(F)):=G(F)\), well-defined by the inclusion. \(\square\)

Thus every non-identifiability claim reduces to exhibiting a pair with equal observation and unequal geometry, while positive claims require proving the implication for all pairs. Observation refinement is monotone: if \(\mathrm{Obs}_2\) factors through \(\mathrm{Obs}_1\), every \(G\) recoverable from \(\mathrm{Obs}_2\) is recoverable from \(\mathrm{Obs}_1\).

Observation levels considered below:

- \(O_{\mathrm{IO}}\): boundary input–output function (or relation) at designated ports.
- \(O_{\mathrm{tr}}\): set of sequential traces (interleaving semantics).
- \(O_{\mathrm{pt}}\), \(O_{\mathrm h}\): sets of labelled pomsets, respectively history-preserving bisimulation.
- \(O_{\mathrm{view}}\): rooted views / accessible information in anonymous distributed networks.
- \(O_{\mathrm{obs}}\), \(O_{\mathrm{int}}\): observational distribution, respectively all single-node interventions, in a structural causal model (SCM).
- \(O_{\mathrm{full}}\): causal reachability among all events (or the full labelled event order).

## 3. Exact examples and bounds

### 3.1 Boundary I/O: same function, different causal order and depth

Take four input events \(i_1,\dots,i_4\) and three AND gates. Both fabrics below have seven events and the same local rule (binary AND):

- **Chain:** \(a_1=i_1\wedge i_2\), \(a_2=a_1\wedge i_3\), \(a_3=a_2\wedge i_4\), with \(a_1\prec a_2\prec a_3\) and corresponding input precedences.
- **Balanced tree:** \(b_1=i_1\wedge i_2\), \(b_2=i_3\wedge i_4\), \(b_3=b_1\wedge b_2\), with \(b_1\prec b_3\), \(b_2\prec b_3\), and \(b_1\parallel b_2\) (incomparable).

Both realize exactly \(O_{\mathrm{IO}}(x_1,x_2,x_3,x_4)=x_1x_2x_3x_4\). Their labelled causal posets are non-isomorphic: height \(4\) vs \(3\) from inputs to output, gate width \(1\) vs \(2\). With inputs observed, boundary output still cannot decide which circuit geometry was used. If internal gate events are observed, the two are distinguished—so non-identifiability is relative to the observation port, not absolute.

### 3.2 Subdivision/refinement: hidden relays and depth are invisible at the boundary

**Proposition 2.** Let \(F\) be a finite fabric with deterministic local rules and designated boundary events. Choose any cover relation \(u\prec v\) and insert a chain of \(k\ge1\) new events \(h_1\prec\cdots\prec h_k\) with \(u\prec h_1\), \(h_k\prec v\), forwarding labels. The resulting \(F_k\) has the same boundary I/O behaviour as \(F\), while \(|E|\) increases by \(k\) and causal distance between \(u\) and \(v\) increases by \(k\). Hence no geometric invariant sensitive to hidden refinement, event multiplicity or boundary-to-boundary distance is recoverable from \(O_{\mathrm{IO}}\). *Proof:* each \(h_j\) copies its unique causal predecessor; the value seen by every original event is unchanged; \(\prec\)-reachability among original events is unchanged. \(\square\)

This is the elementary form of hidden synchronization/relay-chain non-identifiability. It also bounds a positive result: intervention tests on *observable* events can recover their transitive causal reachability in non-degenerate acyclic settings, but cannot recover whether a reachability edge was direct or mediated by hidden events. Boundary causal order is recoverable; its cover relation and microscopic geometry are not.

**Resource qualification.** If unbounded local memory/computation is permitted, any computable boundary function can be implemented on a single distinguished event of any connected causal fabric (centralized simulation), so every fabric lies in every computable I/O fibre. Bounds on local fan-in, state, event count or causal depth are therefore necessary for non-trivial geometry recovery, and even then they typically force only lower bounds (e.g. fan-in-2 depth at least \(\lceil\log_2 n\rceil\)), not a unique causal order. Arbitrary joint encodings and hidden synchronization can simulate further geometry changes.

### 3.3 Concurrency vs nondeterministic choice: trace equivalence forgets causal order

Use labelled prime event structures \((E,\le,\#,\ell)\), with causality and conflict as in [vGG01, p. 238]. Consider:

- \(P=a\parallel b\): two events \(a,b\), incomparable, no conflict; configurations \(\varnothing,\{a\},\{b\},\{a,b\}\).
- \(Q=ab+ba\): two conflicting chains \(a_1<b_1\) and \(b_2<a_2\) [CDP87; vGG01, Example 2.1, pp. 241–242].

**Exact equivalence.** \(\mathrm{SeqTraces}(P)=\mathrm{SeqTraces}(Q)=\{\varepsilon,a,b,ab,ba\}\): they are interleaving trace equivalent and interleaving bisimilar [vGG01, pp. 240–242].

**Different causal geometry.** \(P\) has a concurrent pair and a configuration containing both events; \(Q\) has none—every \(Q\)-configuration is a chain. Step semantics distinguishes them because step \(\{a,b\}\) is enabled in \(P\) but not \(Q\) [vGG01, p. 242]. Thus \(O_{\mathrm{tr}}\) does not recover concurrency or conflict structure.

**Failure under refinement.** Refine action \(a\) to \(a_1\to a_2\). Then the refined \(P\) allows trace \(a_1ba_2\), while refined \(Q\) does not [vGG01, Example 2.1, p. 242]. Interleaving trace and bisimulation equivalences are therefore not preserved by refinement; any semantics intended to support compositional substitution or substructure construction must retain causal partial order. Pomset-trace equivalence and history-preserving bisimulation are refinement-stable [vGG01, p. 243, p. 246]. But even the finest behavioural equivalence considered there satisfies \(a\sim_h a+a\) (one event vs two conflicting identical events) [vGG01, p. 246], so event multiplicity/duplication is also not behaviourally recoverable; full event-structure isomorphism is too fine to be an observational notion.

### 3.4 Anonymous networks: covering fibres, and the minimum base as maximal recoverable geometry

[BV01] models a network as a strongly connected coloured graph \(G\), with a protocol whose local update depends on the multiset of in-neighbour states.

- **Graph fibration** \(\phi:G\to B\): for every arc \(a\) of \(B\) and every node \(i\in G\) with \(\phi(i)=\mathrm{target}(a)\), there is a unique arc \(\tilde a_i\) into \(i\) with \(\phi(\tilde a_i)=a\) and \(\mathrm{target}(\tilde a_i)=i\) [BV01, §3.4, p. 6].
- **Lifting Lemma** [BV01, Lemma 1, §3.4, PDF p. 8]: if \(\phi:G\to B\) is a fibration, every synchronous computation \(x_0,x_1,\ldots\) on \(B\) lifts fibrewise to \(G\) via \((x_t^\phi)_i=x_t^{\phi(i)}\); it terminates in the same number of steps and outputs are fibrewise equal. Consequently, two networks \(G,H\) fibred over a common base \(B\) cannot be distinguished by any anonymous protocol on lifted inputs.
- **Theorem 1** [BV01, PDF p. 9]: every graph \(G\) has, up to isomorphism, a unique fibration-prime **minimum base** \(O_G\) such that \(G\) fibres onto \(O_G\); \(G,H\) have a common base iff \(O_G\cong O_H\); two nodes of \(G\) have the same view iff they lie in the same fibre of \(G\to O_G\); and \(O_G\) is uniquely characterized by the set of views. [BV01, Theorem 3, PDF p. 11] turns this into an exact characterization of computable relations over a network class.

Thus the **maximal geometry recoverable from anonymous computation is the minimum base**. Covering multiplicity and any geometry lost by collapse to that base are not recoverable. The primary source's Figure 5 uses two distinct networks over a common base to prove majority non-computable on the class [BV01, pp. 8–9].

**Explicit finite witness.** In the uncoloured/portless variant, let \(C_3\) and \(C_6\) be 3- and 6-cycles viewed as 2-in-regular directed graphs. Both admit the constant fibration onto the one-vertex graph with two loop arcs, which is fibration-prime. By the Lifting Lemma, for any anonymous synchronous protocol and any input lifted from the base (uniform input), the state of every node in \(C_3\) and in \(C_6\) is identical at every round, and the global outputs coincide. Yet the geometries differ in size \(3\) vs \(6\), diameter \(1\) vs \(3\), and girth \(3\) vs \(6\). This instantiates the view theory of [YK96]: a processor's view contains all information it can use (Lemma 5, §3.2), and by Norris's theorem a depth-\((n-1)\) truncation determines the full view (Lemma 3, §3.1; [Nor95]). If the exact network size, unique IDs, or port asymmetries are supplied, this equivalence is broken—precisely because that information refines the observation.

### 3.5 Observational vs interventional causal geometry: Markov equivalence

Let geometry be a causal DAG \(D\) over observed variables, and observation be the compatible joint distributions (or conditional independences).

**Exact deterministic witness.** Let \(U\) be a fair latent bit.

- \(M_1\) (chain \(X\to Z\to Y\)): \(X:=U,\ Z:=X,\ Y:=Z\).
- \(M_2\) (fork \(X\leftarrow Z\to Y\)): \(Z:=U,\ X:=Z,\ Y:=Z\).

Both yield exactly the same observed law: \(X=Z=Y\) is uniform on \(\{0,1\}\). Both DAGs have skeleton \(X-Z-Y\) and no unshielded collider. Under \(\mathrm{do}(X=0)\), however, \(M_1\) forces \(Z=Y=0\), whereas \(M_2\) leaves \(Y=Z=U\) and \(P(Y=1\mid\mathrm{do}(X=0))=1/2\). Hence the two geometries are observationally equivalent but interventionally distinguishable.

**General characterization.** By Verma–Pearl, two DAGs are Markov equivalent iff they have the same skeleton and the same unshielded colliders [VP90; stated and used as Theorem 1 in Ch02, p. 452]. The unique observational invariant is the completed PDAG/essential graph (compelled vs reversible edges) [Ch02, Lemma 2, p. 453]. Therefore:

- From observational data alone, causal geometry is recoverable only up to a Markov equivalence class, not as a DAG.
- With all single-variable interventions (under causal sufficiency, faithfulness and no cancellation), all ancestor relations are identifiable and the DAG is the transitive reduction; the exact \(M_1/M_2\) pair is already separated by one intervention.
- Limited intervention sets leave larger interventional equivalence classes; latent confounders enlarge observational ambiguity further. These are qualifications, not consequences of the unimodal examples above.

This is a structural-causal-model analogue, not an anonymous-event-poset theorem; transferring it requires declaring independent mechanisms and an intervention semantics.

### 3.6 Boundary: even full causal order recovers only conformal metric data

In the continuum spacetime setting, Malament's theorem states that for past- and future-distinguishing, time-oriented spacetimes, a bijection preserving the chronological relation in both directions is a smooth conformal diffeomorphism: causal order determines topology and conformal geometry, not the conformal scale [Mal77, as quoted in Rub09, pp. 6–7; original not directly inspected]. This is the continuum counterpart of the H4 boundary: if the fabric is the causal order, the poset is known once observed; any metric/scale representation is recovered only up to conformal factor. In discrete causal sets, order plus cardinality is the standard volume convention; other volume assignments are extra representation choices.

## 4. Synthesis: when is geometry recoverable?

| Observation semantics | Exact equivalence | Geometry recoverable | Exact witness of non-identifiability |
|---|---|---|---|
| Boundary I/O \(O_{\mathrm{IO}}\) | same boundary function/relation | boundary function; boundary causal reachability under interventions | 4-input AND chain vs balanced tree; relay subdivision |
| Sequential traces / interleaving bisim | same trace language / interleaving bisim | sequential behaviour only | \(a\parallel b\) vs \(ab+ba\) |
| Pomsets / history-preserving bisim | same pomsets / h-bisim | causal order per run, up to event duplication | \(a\) vs \(a+a\) |
| Anonymous views / fibrations | same minimum base / view equivalence | minimum base \(O_G\) only | \(C_3\) vs \(C_6\); common-base networks |
| Observational SCM | Markov equivalence | essential graph (completed PDAG) | chain vs fork deterministic copies |
| All interventions SCM | same ancestor relation | DAG, under sufficiency/faithfulness/no cancellation | \(M_1\) vs \(M_2\) separated |
| Full event causal order | order isomorphism | the causal poset itself; continuum metric only up to conformal factor | Malament conformal class |

Three sharp consequences:

1. **No extensional necessity of geometry.** Without resource/locality assumptions or internal/interventional access, every geometric invariant listed above fails the kernel condition. Claims that coherent computation forces a particular causal geometry must specify which observation semantics and which resource bounds are assumed; otherwise refinement, serialization, covering and central simulation make the claim non-identifiable.
2. **The kernel has canonical quotients, not chaos.** For anonymous local computation the canonical quotient is the fibration-prime minimum base; for observational SCM it is the completed PDAG; for boundary observation it is the boundary function plus (under interventions) boundary causal reachability. These are genuine positive recoverability results: they state exactly what maximal geometry survives a given observation level.
3. **Generativity selects causal partial order as the semantic floor.** If a computation can construct, refine or substitute substructures, the equivalence used to identify "the same computation" must be a congruence under refinement. Interleaving trace/bisimulation equivalence is not [vGG01, p. 242]; pomset/history-preserving semantics are [vGG01, pp. 243, 246]. Thus coherent extended computation must retain causal order even when full geometry is not identifiable from extensional behaviour. This is the clearest necessary condition on a causal fabric emerging from H4: not a specific dimension or topology, but a refinement-stable causal partial-order semantics with a recoverable minimal quotient.

## 5. Open questions and limitations

- Characterize the maximal recoverable geometry for general asynchronous, heterogeneous, non-regular fabrics; the minimum-base theorem covers the synchronous anonymous graph model, not event structures with conflicts.
- Resource-bounded identifiability: which geometric invariants become recoverable when local state, fan-in, event count or causal depth are bounded, and which lower bounds are tight?
- Exact interventional-equivalence classes under partial intervention sets; latent variables and unfaithful/cancelling mechanisms are not treated in our SCM examples.
- The Malament boundary is quoted from secondary presentation; its hypotheses and exact conformal-isometry conclusion should be verified against the 1977 original before load-bearing use.
- No tensor-network gauge or quantum-causal equivalence literature was checked in the time available; those remain separate lanes.

## 6. Primary sources checked (exact bibliography, URLs, theorem/page locations)

1. **[DIR]** `/home/erikg/causal-fabric/DIRECTION.md` (29 December 2026).
2. **[PROG]** `/home/erikg/causal-fabric/COMPUTATION_AS_SPACETIME_PROGRAM.md` (1 January 2027).
3. **[CDP87]** L. Castellani, G. De Michelis, L. Pomello, "Concurrency vs Interleaving: An Instructive Example," *Bulletin of the EATCS* 31 (1987), 12–15 (vGG reference prints "Castellano" and pp. 12–15; DBLP lists pp. 12–14). Cited via [vGG01].
4. **[vGG01]** R. J. van Glabbeek, U. Goltz, "Refinement of Actions and Equivalence Notions for Concurrent Systems," *Acta Informatica* 37(4–5) (2001), 229–327, DOI 10.1007/s002360000041. Read extended abstract, pp. 237–248: https://cgi.cse.unsw.edu.au/~rvg/pub/refinement89.pdf and https://ir.cwi.nl/pub/2030/2030D.pdf. Definitions p. 238; Example 2.1 pp. 241–242; refinement failure p. 242; pomset/history-preserving discussion pp. 243–246; \(a\sim_h a+a\) and refinement theorem p. 246.
5. **[BV01]** P. Boldi, S. Vigna, "An Effective Characterization of Computability in Anonymous Networks," DISC 2001, LNCS 2180, pp. 33–47, DOI 10.1007/3-540-45414-4_3. PDF: https://vigna.di.unimi.it/ftp/papers/Effective.pdf. Fibration definition §3.4 p. 6; Lifting Lemma §3.4 PDF p. 8; Theorem 1 PDF p. 9; Theorem 3 PDF p. 11. Page numbers are PDF pages of the author version.
6. **[YK96]** M. Yamashita, T. Kameda, "Computing on Anonymous Networks. I. Characterizing the Solvable Cases," *IEEE Transactions on Parallel and Distributed Systems* 7(1) (1996), 69–89, DOI 10.1109/71.481599. PDF: https://www2.cs.sfu.ca/~tiko/publications/anonyPt1.pdf. View Definition 1 §3.1; Norris Lemma 3 §3.1; Lemma 5 ("view contains all information") §3.2.
7. **[Nor95]** N. Norris, "Universal covers of graphs: isomorphism to depth \(n-1\) implies isomorphism to all depths," *Discrete Applied Mathematics* 56(1) (1995), 61–74, https://www.sciencedirect.com/science/article/pii/0166218X93E0133J.
8. **[VP90]** T. Verma, J. Pearl, "Equivalence and Synthesis of Causal Models," *Proceedings of the Sixth Conference on Uncertainty in Artificial Intelligence (UAI-90)*, pp. 255–270 (DBLP; some reprints pp. 255–268). PDF: https://ftp.cs.ucla.edu/pub/stat_ser/R150.pdf. The PDF scan was not machine-readable; the theorem is verified in [Ch02].
9. **[Ch02]** D. M. Chickering, "Learning Equivalence Classes of Bayesian-Network Structures," *Journal of Machine Learning Research* 2 (2002), 445–498, https://jmlr.org/papers/volume2/chickering02a/chickering02a.pdf. Equivalence definition p. 447; Theorem 1 (Verma–Pearl characterization) p. 452; Lemma 2 (unique completed PDAG) p. 453.
10. **[Mal77]** D. B. Malament, "The class of continuous timelike curves determines the topology of spacetime," *Journal of Mathematical Physics* 18(7) (1977), 1399–1404. Original not directly inspected; theorem statement and past/future-distinguishing hypotheses read in [Rub09].
11. **[Rub09]** J. L. Rubin, "Conformal proper times according to the Woodhouse causal axiomatics of relativistic spacetimes," arXiv:0906.2822, pp. 6–7 (quoting Malament's theorem). https://arxiv.org/pdf/0906.2822.
