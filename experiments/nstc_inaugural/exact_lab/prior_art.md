# Prior-art audit for the NSTC inaugural exact lab

Audit date: 2026-12-27.  Search tools: `web_search`, `fetch_content`,
`source_check`.  Caveat: automated `source_check` returned "unclear" status
(passages retrieved, semantic scorer unavailable), so the passages below were
inspected manually; some entries are metadata/abstract-level only and are
marked accordingly.  This is a modest targeted search, not a systematic
novelty proof.  No source inspected states the exact finite identifiability
census/question implemented in `core.py`.

## 1. Traces, dependence and trace languages (classical)

* **Antoni Mazurkiewicz, "Introduction to Trace Theory", Chapter 1 of
  *The Book of Traces*, V. Diekert & G. Rozenberg (eds.), World Scientific,
  1995, pp. 3–40.**  PDF retrieved:
  <https://www.mimuw.edu.pl/~sl/teaching/23_24/TW/LITERATURA/book-of-traces-intro.pdf>
  (accessed 2026-12-27; 39 pages extracted).
  - Inspected definitions: §1.3 "Dependency and Traces" defines a dependency
    \(D\) as a finite reflexive symmetric relation, independency
    \(I=(\Sigma_D\times\Sigma_D)\setminus D\), trace equivalence as the least
    congruence with \(ab=ba\) for \((a,b)\in I\) (Eq. 1.4); Proposition 1.3.3
    and Theorem 1.3.4 (Levi Lemma for traces); §1.4 "Dependence Graphs"
    (d-graphs and causal ordering of symbol occurrences); §1.7 "Trace
    Languages" defines a trace language over \(D\) as a set of traces and a
    string language \(L\) as (existentially) consistent with \(D\) when
    \(L=\bigcup[L]_D\) (Eq. 1.43).
  - Relation to this lab: our log languages are finite sets of string words of
    all linear extensions of a finite poset with an occurrence-labelling
    \(\lambda\).  The derived \(I_L\) is the largest adjacent-swap invariance
    relation of a finite word language; our audit verifies \(L\) is trace
    closed for \(I_L\) on all 3018 language classes in the grid (0
    violations).  Caveat: Mazurkiewicz's dependency \(D\) is declared on
    *action types* before traces; here events are occurrences with a poset
    order and types are a coarse observation.  Consequently \(D_L\) need not
    equal event-level causal comparability even when the world is uniquely
    recoverable: for the unique chain \(0\prec1\prec2\) with distinct labels
    `abc`, \(I_L\) contains \((0,2)\) because `0` and `2` are never adjacent in
    the unique word, while events 0 and 2 are comparable.
* **Volker Diekert, *Combinatorics on Traces*, Lecture Notes in Computer
  Science 454, Springer, 1990.**  DOI
  <https://doi.org/10.1007/3-540-53031-2>, publisher page
  <https://link.springer.com/book/10.1007/3-540-53031-2>.  Metadata/abstract
  inspected via search: comprehensive algebraic-combinatorial study; Chapter
  2 covers Ochmański's characterization of recognizable trace languages and
  Zielonka's asynchronous automata.  Caveat: book not retrieved in full; used
  only as context for classical trace theory.
* **IJsbrand Jan Aalbersberg and Emo Welzl, "Trace languages defined by
  regular string languages", RAIRO Informatique théorique et Applications
  20(2) (1986) 103–119.**  PDF:
  <https://www.numdam.org/article/ITA_1986__20_2_103_0.pdf>.  Abstract/opening
  inspected: concurrent alphabet \((\Sigma,C)\), trace monoid, trace language
  membership; classical source for trace-language notions.
* **Andrzej Ehrenfeucht, Hendrik Jan Hoogeboom, Grzegorz Rozenberg, "On the
  structure of recognizable languages of dependence graphs", RAIRO
  Informatique théorique et Applications 27(1) (1993).**  DOI
  <https://doi.org/10.1051/ita/1993270100071>.  Landing page inspected;
  context for dependence graphs and languages.  Caveat: not needed for any
  theorem here.
* **Web search result on the largest independence relation.**  A result from a
  Dagstuhl MFCS 2026 proceedings page and the FoSSaCS 2000/CSR 2006 pages
  stated that a language need not identify a unique intended independence
  relation, and that \(I_L\) is the largest relation under which \(L\) is
  trace-closed; the direct PDF URLs returned HTTP 404 and were not fetched.
  This is consistent with our chain `abc` witness; we rely on the primary
  Mazurkiewicz definition and the executable witness rather than those
  snippets.

## 2. Finite posets and linear extensions (classical)

* **PlanetMath, "Extension of a poset".**
  <https://planetmath.org/ExtensionOfAPoset> (accessed 2026-12-27).
  Passage inspected: every poset is the intersection of all of its linear
  extensions; if \((a,b)\) is not in the intersection, a linear extension
  containing \((a,b)\) can be constructed.  Caveat: tertiary reference; the
  statement is standard and we also verify the injective-label reconstruction
  exhaustively for \(n\le5\) (4231 worlds at \(n=5\)).  Our unique-label
  recovery proposition is a direct corollary.
* **Milan Studený and Václav Kratochvíl, "Graphical view on linear extensions
  of finite posets", arXiv:2511.11785 (2025 preprint).**
  <https://arxiv.org/abs/2511.11785>, HTML
  <https://arxiv.org/html/2511.11785v2>.  Abstract inspected: one
  cryptomorphic presentation of a finite poset is its set of linear
  extensions; permutohedral graph view.  Caveat: 2025 preprint, not
  peer-reviewed in this audit; not used as a load-bearing source.
* **Proceso L. Fernandez, Lenwood S. Heath, Naren Ramakrishnan et al.,
  "Mining posets from linear orders", Discrete Mathematics, Algorithms and
  Applications (2013).**  DOI
  <https://doi.org/10.1142/S1793830913500304>.  Metadata/abstract inspected:
  reconstructing a poset or set of posets from a set of linear orders.
  Caveat: applied reconstruction setting, no label projection or event-type
  identifiability census; not directly comparable.
* **Lenwood S. Heath and Ajit Kumar Nema, "The Poset Cover Problem", Open
  Journal of Discrete Mathematics 3 (2013) 101–111.**
  <https://doi.org/10.4236/ojdm.2013.33020>.  Context only: linear extensions
  and poset reconstruction; not cited for a specific theorem.

## 3. Weak orders / ordinal sums of antichains

* **"Comparability Graphs", draft chapter of the Posets 2011 workshop
  (Chapter 3), §3.3.2 "Weak Orders".**
  <https://workshop.tcs.uj.edu.pl/posets2011/archive/attachements/DraftChapters/3-comparability.pdf>
  (search snippet inspected; PDF not anonymously fetched in full).  Passage:
  a weak-order poset has transitive incomparability; equivalently elements
  partition into antichains \(A_1,\dots,A_k\) with every element of \(A_i\)
  below every element of \(A_j\) for \(i<j\) (ordinal sum of antichains).
  Caveat: lecture/draft chapter; terminology "strict weak order" also appears.
* **Stanford CS103 course handout, "Problem Six: Strict Weak Orders".**
  <https://web.stanford.edu/class/archive/cs/cs103/cs103.1184/handouts/190%20Problem%20Set%203.pdf>
  (search snippet: strict weak order = ordered partition into equivalence
  classes; layers totally ordered).  Caveat: course material, not a research
  primary source.
* Relation to this lab: we define `tick_layered` directly via a partition into
  antichains with all cross-tick pairs ordered, and independently check
  equivalence with transitivity of incomparability for all 63 unlabelled
  posets on 5 elements and all smaller posets in `verifier.py`
  (`prop_tick_direct` vs `core.poset_tick_layered`), 0 mismatches.  The
  clock interpretation (a global discrete time tick per layer with every
  earlier event before every later event) is our declared specialization, not
  a claim from the order-theory sources.

## 4. Happened-before and event structures

* **Leslie Lamport, "Time, Clocks, and the Ordering of Events in a
  Distributed System", Communications of the ACM 21(7) (July 1978) 558–565.**
  DOI <https://doi.org/10.1145/359545.359563>, PDF
  <https://lamport.org/pubs/time-clocks.pdf> (snippets and opening inspected;
  DOI metadata via search).  Passage: happened-before is a partial order;
  concurrent events are incomparable; timestamps / total order can be
  consistent with causal order without being causal; a total order may order
  events that are not causally related.  Caveat: Lamport's model has processes
  and messages, whereas this lab uses finite event posets with arbitrary
  observable type maps; we do not attribute Lamport's theorem to our
  identifiability facts.
* **Glynn Winskel, "Event structures" / Winskel & Nielsen, "Models for
  Concurrency".**  PDF:
  <https://www.cst.cam.ac.uk/~gw104/winskel-nielsen-models-for-concurrency.pdf>
  and <https://www.cl.cam.ac.uk/~gw104/mfps13-probstrats.pdf> (search snippets
  inspected).  Passage: configurations and their linear extensions; trace
  languages of event structures; concurrent behavior vs linearizations.
  Caveat: our worlds are finite partial orders without conflict or
  consistency relations; general event structures are richer and could be
  explored additively.

## 5. Adjacent applied literature: process mining / concurrency inference

* **Sander J. J. Leemans, Sebastiaan J. van Zelst et al., "Partial-order-based
  process mining: a survey and outlook", Knowledge and Information Systems
  (published online 2022-11-02).**
  <https://doi.org/10.1007/s10115-022-01777-3>.  Abstract inspected: event logs
  are total sequences; partial orders / event structures used to model
  concurrency; concurrency inference from event logs.  Caveat: survey of
  applied process discovery; completeness/guarantees differ; not the same
  finite model-checking question.
* **Sabine Folz-Weinstein, Robin Bergenthum, Christian Beecks, "Partially
  Ordered Event Logs and Concurrency Oracles", AWPN 2024.**
  DOI <https://doi.org/10.18420/awpn2024-01> (search metadata).  Abstract:
  partial-order event logs and concurrency oracles; activity concurrency from
  incomplete logs.  Caveat: applied concurrency detection at activity-type
  level; no event-instance poset identifiability census.
* **Abel Armas-Cervantes, Marlon Dumas, Marcello La Rosa et al., "Local
  Concurrency Detection in Business Process Event Logs", ACM TOSEM (2019).**
  <https://doi.org/10.1145/3289181>.  Abstract inspected: concurrency
  relations at event-type level; local concurrency detection.  Caveat:
  highlights exactly the type-vs-occurrence conflation that our unique-label
  vs coarse-label census makes exact.

## 6. Novelty assessment (modest, search-based)

Inspected ingredients are classical: trace closure/dependence graphs
(Mazurkiewicz; Diekert), poset recovery from all linear extensions
(standard), weak orders as ordinal sums of antichains (order theory), and
causal partial orders vs linearizations (Lamport; Winskel).  What appears
formulated/computed here — and not found verbatim in the inspected sources —
is the exact finite *identifiability/interchangeability census* for the six
structural properties over all labelled posets for \(n\le5,k\le3\), including:

* minimal proper-language interchangeable pairs for height, width, seriality,
  `tick_layered`, `equigraded`, `ranked`;
* forced-false `tick_layered` languages (refuting the existence of a global
  layered tick clock, both with distinct labels and with a binary alphabet);
* positive partial identifiability (height pinned while width varies), and
  exact height/width interval-attainment checks;
* the silent-event depth/width unboundedness and tick flipping certificates;
* the exact \(I_L\) vs event-comparability audit (1947 world records where
  event comparability is missing from adjacent-swap language dependence;
  0 reverse-direction cases; 0 trace-closure violations).

These are bounded finite model-checking results plus two short general
propositions (injective-label recovery and silent-event unboundedness), not
asymptotic classification theorems.  No literature-priority claim is made.
