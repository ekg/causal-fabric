# Lane E — Literature evidence record

All sources below were retrieved with `web_search`/`fetch_content` during this
lane run.  Snippets were treated as leads only; the quoted statements and
locations are from the fetched primary/review text.  Where a primary source
could not be fetched, that limitation is stated explicitly.

Scope note: these sources motivate and bound the operational distinctions in
`model.py`/`controls.py`; the Lane-E finite prototype is not claimed to
reproduce any of their empirical or population-dynamical claims.

## 1. Cumulative culture / ratchet

- **Tennie, C., Call, J. & Tomasello, M. (2009).** “Ratcheting up the ratchet:
  on the evolution of cumulative culture.” *Phil. Trans. R. Soc. B*
  **364**(1528), 2405–2415. doi:10.1098/rstb.2009.0052.
  URL: https://pmc.ncbi.nlm.nih.gov/articles/PMC2865079/
  Fetched full PMC text.  §1 (p. 2405): “Human cultural transmission is thus
  characterized by the so-called ‘ratchet effect’, in which modifications and
  improvements stay in the population fairly readily (with relatively little
  loss or backward slippage) until further changes ratchet things up again.”
  Contrasts ape traditions in a “zone of latent solutions” with human
  cumulative modification.  **Use:** retention plus further modification, not
  mere invention or copying; motivates separating replication from
  accumulation and requiring retention across steps.
- **Lewis, H. M. & Laland, K. N. (2012).** “Transmission fidelity is the key to
  the build-up of cumulative culture.” *Phil. Trans. R. Soc. B* **367**(1599),
  2171–2180. doi:10.1098/rstb.2012.0119.
  URL: https://pmc.ncbi.nlm.nih.gov/articles/PMC3385684/
  Fetched full PMC text.  Table 1 defines a cultural trait’s complexity as
  “the number of steps required to produce the trait”; measures include number
  of traits, mean/lineage complexity, seed-trait count and utility; they
  distinguish a large number of simple traits from cumulative culture.
  **Use:** motivates moving beyond count/complexity proxies toward construction
  cost, reuse and amortisation; pre-registers that our cost measures are
  finite analogues, not the same population model.
- **Mesoudi, A. & Thornton, A. (2018).** “What is cumulative cultural
  evolution?” *Proc. R. Soc. B* **285**(1880), 20180712.
  doi:10.1098/rspb.2018.0712.
  URL: https://pmc.ncbi.nlm.nih.gov/articles/PMC6015846/
  Fetched full PMC text.  §2 gives core criteria (i) behavioural change, (ii)
  social transfer, (iii) performance improvement, (iv) repetition generating
  sequential improvement.  §3 adds extended criteria: (a) multiple
  functionally dependent traits, (b) diversification into lineages, (c)
  recombination, (d) cultural exaptation, (e) cultural niche construction.
  Says open-ended human CCE likely relies on extended criteria, contrasted
  with single-trait single-optimum studies.  **Use:** direct conceptual
  separation of differentiation/diversification (b) from functional
  dependence/accumulation (a) and open-endedness; our differentiation control
  lacks functional dependence.
- **Kempe, M., Lycett, S. J. & Mesoudi, A. (2014).** “From cultural traditions
  to cumulative culture: parameterizing the differences between human and
  nonhuman culture.” *J. Theor. Biol.* **359**, 29–36.
  doi:10.1016/j.jtbi.2014.05.046.
  URL: https://www.alexmesoudi.com/publication/kempe-cultural-2014/Kempe_Lycett_Mesoudi_JTB_2014.pdf
  Fetched PDF.  Model 2 (p. 32): “The trait has an infinite number of
  complexity levels. Learning any given level is dependent on having learned
  all previous levels.”  p. 33 reports stability criterion \(an>1\), linear
  increase of mean level with number of demonstrators \(n\), and nonlinear
  increase with social-learning accuracy \(a\).  **Use:** prior art for
  unbounded ordered levels with sequential dependence; our open family is a
  deterministic construction-cost analogue, not a transmission-dynamics claim.

## 2. Open-endedness and adaptive activity

- **Banzhaf, W., Baumgaertner, B., Beslon, G., Doursat, R., Foster, J. A.,
  McMullin, B., de Melo, V. V., Miconi, T., Spector, L., Stepney, S. & White,
  R. (2016).** “Defining and simulating open-ended novelty: requirements,
  guidelines, and challenges.” *Theory in Biosciences* **135**(3), 131–161.
  doi:10.1007/s12064-016-0229-7.
  URL: http://www.cs.mun.ca/~banzhaf/papers/OEE_2016.pdf
  Fetched PDF.  pp. 141–142: Type-0 novelty = variation (values within existing
  modelled state space); Type-1 novelty = innovation (changes the model: adds
  a new type/relationship, changes state-space combinatorics); Type-2 novelty
  = emergence (changes the meta-model or adds a level).  Abstract: open-endedness
  is “the continual production of novelty”; §Open-endedness and novelty notes
  the definition is relative to a model/meta-model.  **Use:** distinguishes
  quantitative variation from qualitatively new outcome types; supports our
  observer-relative finite notion of novel transformation outcome; also warns
  that our declared growing lift schema is supplied, not a Type-2 emergence
  claim.
- **Bedau, M. A., Snyder, E. & Packard, N. H. (1998).** “A Classification of
  Long-Term Evolutionary Dynamics.” In *Artificial Life VI*, MIT Press,
  pp. 189–198.
  URL: https://people.reed.edu/~mab/publications/papers/alife6.pdf
  Fetched PDF.  Equations (1)–(8) define diversity \(D(t)\), activity counters,
  total/mean cumulative evolutionary activity, and new evolutionary activity.
  Classes 1–3: no adaptive activity, bounded adaptive activity, unbounded
  adaptive activity; the authors note the classes are not logically exhaustive.
  Neutral shadow used as a matched random-selection control.  **Use:**
  unbounded-vs-bounded distinction; neutral/shuffle controls; our unbounded
  family is domain-relative over growing \(n,K\), not a claim of unbounded
  adaptive activity in one finite run.
- **Lehman, J. & Stanley, K. O. (2011).** “Abandoning objectives: evolution
  through the search for novelty alone.” *Evolutionary Computation* **19**(2),
  189–223. doi:10.1162/EVCO_a_00025.
  URL: https://gwern.net/doc/reinforcement-learning/exploration/2011-lehman.pdf
  Fetched PDF.  Defines novelty in terms of an explicit behaviour space and
  novelty metric relative to an archive; explicitly allows “any behavior
  characterization and any novelty metric.”  **Use:** observer/behaviour-
  characterisation dependence; motivates testing several observers (our
  `types` observer ties where `bundle`/`effect` separate chain from copies).

## 3. Construction cost, recursive reuse and autocatalytic closure

- **Sharma, A., Czégel, D., Lachmann, M., Kempes, C. P., Walker, S. I. &
  Cronin, L. (2023).** “Assembly theory explains and quantifies selection and
  evolution.” *Nature* **622**(7982), 321–328.
  doi:10.1038/s41586-023-06600-9.
  URL: https://pmc.ncbi.nlm.nih.gov/articles/PMC10567559/
  Fetched full PMC text.  Assembly index \(a_i\) is “the shortest number of
  steps required to generate the object from basic building blocks” by
  recursive construction, with objects formed on a pathway added back to the
  pool for reuse; assembly possible / contingent / observed distinguish
  physical, historical and actually observed spaces; Eq. (1) combines assembly
  index and copy number; copy number alone cannot detect selection.  **Use:**
  direct precedent for recursive construction cost and reuse; our cost profiles
  and matched-copy controls are finite analogues.  We do not claim chemical
  assembly theory's experimental results.
- **Hordijk, W. & Steel, M. (2018).** “Autocatalytic Networks at the Basis of
  Life’s Origin and Organization.” *Life* **8**(4), 62.
  doi:10.3390/life8040062.
  URL: https://www.mdpi.com/2075-1729/8/4/62
  Fetched full MDPI text.  §4 defines a RAF set: every reaction is catalysed
  by a molecule in the set or food set, and all reactants are generated from
  food using only reactions in the set.  §5: if any RAF exists there is a
  unique maximal RAF; the maxRAF and subRAFs form a poset, with closed RAFs and
  hierarchical catalytic closure discussed as relevant to evolvability.
  **Use:** catalytic closure and reusable catalysts as prior art for
  retained organisation; supports the retention ablation.  The unique-maxRAF
  result is originally Hordijk & Steel (2004), *J. Theor. Biol.* **227**(4),
  451–461, doi:10.1016/j.jtbi.2003.11.020; its primary PDF returned HTTP 503
  in this run, so the theorem number was not independently checked here—only
  the review's §5 statement is relied on.

## 4. Replication versus reproduction

- **Sayama, H. & Nehaniv, C. L. (2025).** “Self-Reproduction and Evolution in
  Cellular Automata: 25 Years After Evoloops.” *Artificial Life* **31**(1), 81;
  arXiv:2402.03961v2.
  URL: https://arxiv.org/html/2402.03961v2
  Fetched arXiv HTML.  §2.1 states Moore’s Criterion for Self-Replication:
  a configuration in an infinite quiescent cellular space is self-replicating
  if for every \(N\ge1\) there is a time with at least \(N\) copies.  §2.2
  lists trivial unbounded replication cases (crystals, spreading activation,
  modulo-prime cellular automata) that are properties of the physics rather
  than activity of individuals.  §2.3 distinguishes self-replication
  (“production of offspring that are exact copies of the parent”) from
  self-reproduction; §2.6 gives von Neumann’s criterion: capacity for
  inheritable mutation in addition to self-replication.  **Use:** precise
  operational separation of replication (unbounded exact-copy multiplicity)
  from generative variation/accumulation; our replication control matches the
  trivial case (copy count grows, repertoire fixed).  Moore (1962) itself was
  not fetched; the criterion above is quoted from Sayama & Nehaniv’s review.
