# Round-17 Wave-9 brief: tri-colored sum-free / Kleinberg frontier

Goal id: `my0oeakz-0nri2n`. Base commit: `2582575`.

## Central question

The Round-17 Wave-8 lanes established for
`T_trivial = sum_{a,b in F_2^2} |a,b,a+b,a+b>` and
`T_pauli = sum_{a,b in F_2^2} (-1)^{a_1 b_2}|a,b,a+b,a+b>`
(and their tensor powers) the support description
`(a,b,a+b,a+b)` with `a,b in F_2^{2n}`, the exact n=2 boxes giving
`sqrt(6) <= Q~(T) <= 4` for both tensors, and exact n=2 monomial maxima
twisted 6 / OA 9.  Wave-9 investigates the reported tri-colored sum-free /
Kleinberg improvement

  `2^{2 H_2(1/3)} = 3.571652... <= Q~(T) <= 4`

for both tensors, its exact relation to asymptotic monomial subrank, whether
coherent (non-monomial) complex local basis changes can bypass the
combinatorial obstruction, whether the Pauli twist changes any invariant, and
what this implies for balanced matched-B spectral-point and geometric-price
separation.

## Mandatory discipline

- Every lane is independent and owns only its declared files.  Read sibling
  lanes only as committed text (`notes.md`, `claims.tsv`, `data/results.json`);
  never import sibling Python modules and never edit sibling paths.
- Field/ring, definitions, quantifiers, hypotheses, asymptotic regime and exact
  computational caps must be explicit in every claim.
- Central claims require exact symbolic/rational/algebraic/GF arithmetic.
  Finite enumeration certifies finite facts only.  Floats/numpy/scipy are at
  most exploratory and never lane evidence.
- Primary literature must be fetched with exact URL/DOI/arXiv version and
  theorem/lemma numbers; never rely on memory.  Record unverified, colliding or
  unrefereed sources honestly.
- Independent novelty/proof audit is required before promoting a claim.
- Preserve prior Round-1–17 results and open problems; do not overclaim
  `omega > 2`, a completed theory, or unsupported priority.
- No full `pytest tests/` or unbounded scans inside a lane; use small exact
  certificates and lane-local tests.  Coordinator runs full quick reproduction.
- Commit owned files with a clear message; report branch, commit, checks,
  tests, results hash, key claims and open risks.
