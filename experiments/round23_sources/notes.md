# Round-23 source and provenance ledger

Fetched and SHA-256 hashed on 2026-12-25:

- **Sun & Jafar**, *Index Coding Capacity: How far can one go with only Shannon
  Inequalities?*, arXiv:1303.7000v1 (2013), IEEE TIT 61(6):3041–3063 (2015):
  PDF sha256 `24466360...`, arXiv e-print source tar sha256 `8278fb0c...`,
  main tex sha256 `35618af4...`, extracted full figure PDF sha256 `91b40b80...`.
  Fig. 1(c) interference sets were read from the rendered figure image and match
  the exact 11-message instance in `round23_separation`.  Caveats: PDF is arXiv
  v1; figure list not OCR; the paper's 13/5 linear code is not used as a proof
  input (we use an explicit independently verified 3-bit clique cover); ZY
  validity is cited classically while our certificate algebra is exact.
- **Zhang & Yeung 1998**, IEEE TIT 44(4):1440–1452, DOI `10.1109/18.681320`:
  PDF sha256 `4f61aae8...`; math glyph extraction garbled, so theorem formula is
  cross-checked from secondary sources and exact polynomial witness arithmetic
  (`ZY = -1` in calibration lane).
- **Dougherty, Freiling & Zeger 2011**, arXiv:1104.3602v1: PDF sha256
  `0e46a170...`; preprint context for non-Shannon/copy-lemma frontier; no
  journal version claimed.
- **Ingleton 1971 / Vámos 1968**: originals not retrieved; secondary Boston–Nan
  2020 Kybernetika PDF sha256 `287d7286...` and Vámos Wikipedia page sha256
  `2323839a...` fetched.  Exact V8 rank/Ingleton defect `-1` is independently
  computed in `round23_calibration`.
- Round-22 artifacts at commit `512b0ec` are referenced as preserved context,
  not as a substitute for new Round-23 verification.

No priority claim, completed-theory claim, or unsupported novelty claim is made.
