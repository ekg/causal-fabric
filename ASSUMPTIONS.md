# Assumption census (living)

## Clock-free interaction theory (G1)

- A1 **Model finiteness:** regions and interface protocols are finite deterministic interactive transducers for exact theorems; infinite/asynchronous extensions require separate limits.
- A2 **Interface semantics:** blocking, quiescence, fairness and composition order are declared; untimed asynchronous traces may stutter only if the protocol permits.
- A3 **Clock accounting:** if a synchronous layered behavior is recovered, either phase is carried in region state or a clock/phase port is explicit; its label/program/interface cost is charged to a declared party.
- A4 **Observation/feedback:** observation maps and feedback fixed-point semantics are fixed; non-unique/ill-defined feedback is a counterexample boundary, not an implicit assumption.
- A5 **Cost unit:** persistent state bits/program/interface bits are declared separately; no physical energy or runtime exchange rate is assumed.

## Compressed CA prediction (G2)

- B1 **Rule encoding:** fixed radius-one ECA/block rule convention; rule-as-input is a separate problem.
- B2 **Input representation:** SLP/grammar size \(g\), exact production rules, binary \(N\), and cyclic/open boundary are declared; SLP size does not count expansion length \(N\).
- B3 **Time representation:** \(T\) in binary vs unary is explicit; unary results do not transfer silently to binary \(T\).
- B4 **Uniformity:** fixed-rule algorithms are uniform in \(g,N,T\); nonuniform per-rule bounds are labeled as such.
- B5 **SPACE/time and query model:** single cell vs full row, online query model, word-RAM vs bit model, and field are stated.
- B6 **Hardness:** reductions use named conjectures (P≠PSPACE etc.) and fixed-vs-input rules uniformly; failure of a search is not hardness.

## Ledger discipline

Any theorem/claim must name the assumptions it consumes. If an assumption is withdrawn or falsified, corresponding claims move to conditional/refuted and `COUNTEREXAMPLES.md` records the witness.


## Round-8 selected target-A lower bound (G3)

- D1 **Rule/field/radius:** fixed binary radius-one ECA, convention `f_R(l,c,h) = (R >> (4*l+2*c+h)) & 1`, GF(2); Rules 60/90/102 (affine complements 195/165/153). Rule 150/105 are explicitly excluded/open.
- D2 **SLP convention:** hash-consed binary-concatenation SLP over terminals `0,1`; `g` counts distinct reachable nodes including terminals; node lengths implicit in `O(log N)` bits; zero blocks `0^k` use `O(log k)` nodes; arbitrary noncanonical-dyadic SLPs are allowed. A unary-length or canonical-only encoding changes the theorem.
- D3 **Parameter/output encoding:** `T` and `i` in binary; single-cell bit output `x_T[i]`; deterministic exact bit/RAM cost measured in `g, log N, log T`. Whole-field output is not claimed.
- D4 **Boundary/cone:** dyadic ring, infinite zero-padded line, or open absorbing block where the entire backward cone lies in `[0,N-1]`; boundary changes are separate claims.
- D5 **Hardness hypothesis:** `P != parity-P` (`FP != #_2 P`); polynomial-time many-one reductions; no failed-search or support-size lower bound. Empty-clause/empty-formula and no-gate edge cases are repaired and total in the current implementation.
- D6 **Novelty discipline:** S1 search-based absence yields `partially_novel`, not a proof that no prior source exists; Frobenius/automaticity/SLP-query ingredients are prior art.
