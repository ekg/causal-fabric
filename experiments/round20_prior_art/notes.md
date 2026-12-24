# Round-20 lane `round20_prior_art`

Owner `round20-prior-art`, prefix `R20PRIOR-`. Baseline commit `2fa96cc`.
Primary-source ledger and novelty audit for the Round-20 four-state graph model
and corrected `G*`.  Owned modules use exact `int`/`bool`/finite sets/SHA-256;
no floats, RNG, clock, third-party libraries or sibling imports occur.

Run:

```bash
python3 -m experiments.round20_prior_art.run_all
python3 -m pytest -q tests/test_round20_prior_art.py
```

## 1. Tool access verification

* `web_search` is **not** available in this worker's tool allowlist; this is
  recorded explicitly (`tool_access.web_search_extension_tool.available=false`).
* HTTPS source retrieval was verified and used: arXiv abs page (HTTP 200),
  arXiv export API (200), arXiv PDF (200), OpenAlex API (200), Crossref API
  (200).
* Publisher blocks recorded: ScienceDirect PDF 403 (several Elsevier
  open-archive URLs), Project Euclid PDF returned an Incapsula challenge HTML
  for Bush 1952, Durham repository 403 for Gadouleau accepted article, Springer
  503 for Betten 2020.  Metadata/abstracts for these were read from
  OpenAlex/Crossref and marked `metadata_only` or `abstract_metadata_only`.
* No web-search response IDs exist for this lane; instead each fetched PDF/HTML
  record has URL, HTTP status, byte count and SHA-256 in `data/results.json`.

## 2. Source ledger coverage (38 records)

Required topics and representative anchors:

| Topic | Sources |
|---|---|
| covering arrays on graphs | `MEAGHER2007_THESIS` (arXiv:math/0701553v1, full PDF), `MEAGHER_STEVENS2005` (DOI metadata), `BUSH1952` |
| qualitative independence | `MEAGHER2007_THESIS` Def 5.2.1, `KATONA2004` (full accepted PDF, Thm 1.1), `KORNER1992`, `GARGANO_KORNER_VACCARO1992` |
| graph homomorphisms | `MEAGHER2007_THESIS` Thm 5.2.7/Example 5.2.8, `HELL_NESETRIL1990` |
| multicoloring | `BONAMY2017_2019_MULTICOLORING` (ESA PDF + TACT DOI), `LOVASZ1975` |
| OA(36,4,6,2) / Tarry | `MEAGHER2007_THESIS` Thm 2.3.3/Cor 2.3.4, `STINSON1984`, `BETTEN2020`, `TARRY1900` (not retrieved; uncertainty preserved) |
| network coding closure | `GADOULEAU2013_CLOSURE` (arXiv:1209.6558v3, Def 2/3, Thm 1/2/3), `GADOULEAU2014_ENTROPY` (arXiv:1307.6059v1 + MDPI PDF), `GADOULEAU_RIIS2011` |
| entropy | `ZHANG_YEUNG1997/1998` (metadata/abstract), `DOUGHERTY2011` (arXiv:1104.3602v1, Definition 1, Sections VIII-IX), `CSIRMAZ2023_GK` |
| graph entropy | `KORNER1973_GRAPH_ENTROPY` (zbMATH only), `ALON_ORLITSKY1996`, `SIMONYI2006_SURVEY` (PDF), `GADOULEAU_RIIS2011` |
| bounded-width CSP | `BARTO_KOZIK2009` (abstract: local consistency characterization), `BARTO_KOZIK2012` (LMCS PDF), `GROHE2007_TREEWIDTH` |
| acyclic joins | `BEERI_FAGIN_MAIER_YANNAKAKIS1983`, `GOTTLOB_LEONE_SCARCELLO2001`, `YANNAKAKIS1981` |
| projective GF(2^t) codes | `DODUNEKOV_SIMONIS1998` (EJC PDF), `LANDJEV2000`, `MANGANIELLO2008_SPREAD_CODES` (arXiv:0805.0507v2, Theorem 1), `GORLA_RAVAGNANI2013_PARTIAL_SPREADS` (arXiv:1306.5609v1, Def 5/6, Remark 5, Lemma 7) |

Each record has exact URL/DOI/arXiv version, retrieval status, theorem
labels/summary, hypotheses, caveats, relation to the four-state model and
corrected `G*`, and a conservative novelty verdict.  Quoted snippets carry
declared ASCII SHA-256 values verified in the check.

## 3. Four-state graph model relation

The declared four-state uniform binary-cap model (`|X|=4`, each edge message a
2-class partition, pair constraints require discrete meet/all ordered pairs) is
exactly a covering array `CA(4,G,2)`: rows indexed by graph vertices, 4 columns,
binary alphabet, adjacent rows qualitatively independent.  Meagher's thesis
Theorem 5.2.7 and Example 5.2.8 give:

> `CA(4,G,2)` exists iff `G -> QI(4,2)`, and `QI(4,2) = K3` (the three balanced
> `2+2` splits `0011,0101,0110`), hence iff `G` is 3-colorable.

Our exact finite check verifies `QI(4,2)` has exactly the three balanced splits
as its active `K3`, and for all 64 graphs on 4 vertices (and all smaller graphs)
homomorphism to `QI(4,2)` agrees with 3-colorability.  Constants `q=1` and the
four unbalanced `1+3` binary partitions are isolated/ineffective on constrained
edges; edgeless graphs remain feasible via constants.  This is a classical
restatement (Meagher 2005; Hell-Nesetril 1990 homomorphism context); multicoloring
(Bonamy et al., Lovasz) is a broader Kneser-target/fractional analogue, not the
same model.

## 4. Corrected G* relation

`G*` (`|X|=4`, `m=7`, all 21 identity pair outputs) is a mixed-alphabet
qualitative-independence/covering-array instance: messages are partitions with
class counts `q_i in {1,2,3,4}`, including constants and repeated discrete
partitions.  Corrected message-model optimum is `2048 = 2^3·4^4` (three balanced
binary splits plus four copies of `0123`); `R4* = 1458`; integer collision bound
`R4c` (`a=(6,2,1,0)`, `sum<=6`) gives 2048 and closes the combined gap.  The
all-distinct-only variant is `2916 = 4·3^6` (six 3-class partitions + identity).
`OA(36,4,6,2)` is a different classical equal-level design (`n=36`, `k=4`
columns, `s=6`, strength 2, equivalent to two MOLS of order 6) and is absent by
Tarry/Stinson; it is background and is **not** re-proved or contradicted by
`G*`.  Katona's binary bound at `n=4` gives max pairwise qualitatively independent
subsets `C(3,1)=3`, matching `QI(4,2)=K3`.

## 5. Novelty verdicts and uncertainty

Conservative verdicts (no priority/unification claim):

* Four-state model iff 3-colorable: classical restatement anchor.
* Corrected `G*` 2048 and distinct-only 2916: finite exact repair/special case
  of qualitative independence/covering-array combinatorics; at most bounded
  certificate novelty.
* Network-coding closure, entropy, graph entropy, multicoloring, bounded-width
  CSP, acyclic joins, projective codes: classical analogous/prior frameworks.
* `OA(36,4,6,2)` non-existence: classical background, not reproved.
* "projective GF(2^t) codes" has no single standard meaning; interpreted as
  projective linear codes/projective multisets/finite-geometry spreads over
  `F_{2^t}` and flagged as an interpretation.

Preserved uncertainties: full texts not retrieved for many Elsevier/IEEE
records (marked metadata/abstract-only; no unverified quantitative theorem
imported); missing `web_search` tool; Tarry 1900 original not retrieved/no DOI;
bounded-width CSP (fixed template) vs bounded treewidth are distinct and neither
is claimed to characterize the growing `Pi(X)` partition-network CSP.


## High-girth spectral source records (audit remediation)

The Round-20 graph lane's conditional high-girth separation is now cross-referenced to this verified ledger:

- `LPS1988`: original author-hosted Combinatorica PDF fetched and byte-hashed; scanned, no text layer, so no quote is fabricated; theorem summary cross-checked against `STIER_LPS_NOTES`.
- `STIER_LPS_NOTES`: fetched secondary expository notes with exact Proposition 10 girth quote and byte hash.
- `HOFFMAN1970`: metadata-only original chapter (not retrieved); inequality corroborated by fetched secondary textbook `SPIELMAN_SAGT2025` Theorem 19.3.1 with exact quote and proof.
- `FRIEDMAN2008`: author manuscript PDF fetched and hashed, with exact abstract quote; Memoirs DOI/arXiv recorded.
- `ERDOS1959`: scanned primary PDF fetched and hashed, with opening quote; used as background only.

No constructive high-girth family is built by the graph lane; the separation remains conditional/qualified and is not claimed as independently verified scalable construction.
