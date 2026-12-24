# Round-22 source ledger

Records primary/secondary sources used across Round 22 with exact URLs/DOIs/arXiv IDs,
fetched file byte counts and SHA-256 hashes, quote hashes, theorem labels, hypotheses, caveats,
round-22 translations and conservative novelty verdicts.

## Primary PDFs fetched (byte/SHA-256 recorded)
- **Zhang & Yeung 1998**, *On Characterization of Entropy Function via Information Inequalities*,
  IEEE Trans. Inform. Theory 44(4):1440–1452, DOI 10.1109/18.681320. Cornell course PDF fetched
  (623000 bytes, sha256 `4f61aae8…`), plus Crossref query JSON. Theorem 3/eq (21) is the classical
  four-variable non-Shannon inequality; PDF math fonts extract with garbled symbols, so the displayed
  formula is cross-checked via independent secondary formulations and our exact polymatroid witness
  with ZY value −1. No clean-text quotation of the formula is claimed.
- **Dougherty, Freiling & Zeger 2011**, *Non-Shannon Information Inequalities in Four Random Variables*,
  arXiv:1104.3602v1 (40 pages) fetched (451575 bytes, sha256 `0e46a170…`). Abstract source shows
  Zhang–Yeung derivable from one auxiliary variable and records further non-Shannon inequalities;
  preprint context only, journal version not verified.
- **Boston & Nan 2020**, *Violations of the Ingleton inequality and revising the four-atom conjecture*,
  Kybernetika 56(5):916–933, PDF fetched (331762 bytes, sha256 `287d7286…`); contextual corroboration
  of Ingleton inequality meaning for abelian groups/linear network codes.
- **Blasiak, Kleinberg & Lubetzky**, *Lexicographic Products and the Power of Non-Linear Network
  Coding*, author PDF fetched (342273 bytes, sha256 `f49d7fd2…`, 28 pages); abstract context for
  index-coding/matroid connections and nonlinear/linear separations. Preprint metadata only.
- **Vámos matroid secondary page** fetched (116487 bytes, sha256 `2323839a…`); original 1968
  manuscript is unpublished/unretrieved, explicitly labelled secondary corroboration.

## Metadata-only / blocked full texts
- **Bar-Yossef, Birk, Jayram & Kol 2011**, *Index Coding With Side Information*, IEEE Trans. Inform.
  Theory 57(3):1479–1494, DOI 10.1109/TIT.2010.2103753; Crossref metadata fetched/verified, publisher
  fulltext blocked. Problem context only; our C5/triangle results are independent self-contained
  exact computations (no quoted theorem number from this paper).
- **Ingleton 1971**, *Representation of matroids*, in Combinatorial Mathematics and Its Applications,
  pp.149–167; original chapter full text/DOI not retrieved; theorem formula corroborated from fetched
  Boston–Nan PDF and standard references; V8 defect −1 independently computed.
- **Reed & Solomon 1960**, *Polynomial Codes Over Certain Finite Fields*, J. Soc. Indust. Appl. Math.
  8(2):300–304, DOI 10.1137/0108018; Crossref metadata fetched, publisher fulltext blocked; classical
  MDS background for our directly verified Vandermonde construction.

## Caveats and scope
No priority, novelty, completed-theory, quantum/SR/physics, biological or agency claim is made.
Metadata-only/unpublished/secondary statuses are preserved explicitly. Source records link to
R22CMP, R22HG, R22IC and R22HIE without importing sibling code; exact witnesses are independently
checked in those lanes and their audit lanes.
