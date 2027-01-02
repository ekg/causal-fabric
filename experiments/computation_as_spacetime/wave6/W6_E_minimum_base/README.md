# W6-E — Minimum Base / Conflict Fibration Laboratory

Stdlib-only, deterministic exact lab accompanying
`notes/computation_as_spacetime/wave6/W6-E-minimum_base.md`.

Carrier: finite **poset event structures** `S = (E, Conf(S), lambda)` with
`Conf(S)` a coherent, prefix-closed family of finite labelled posets
(Baldan–Raffaetà, arXiv:1907.07042v1 Def. 1–2 p. 4).  This includes prime
conflict fabrics, asymmetric/flow structures, and the rooted branching
fabrics B, P, V of Wave-4 T7/R7.

Definitions implemented:
- `weak ACF`: set-only anchored configuration fibration (conditions A1–A4 with
  local orders forgotten).
- `poset ACF`: A1 strong configuration morphism, A2 order well-definedness,
  A3 base coverage, A4 anchored unique extension lifting (UEL).
- `proper (weak/history-profile)`: A5 — events in the same fibre have equal
  sets of isomorphism classes of principal histories (labelled or unlabelled).
- `history-surjective`: every labelled base principal history at `p(x)` is
  isomorphic to `p(H)` for some `H in Hist_P(x)` (not implied by ACF).

Files:
- `minimum_base.py` — definitions, fibration/base enumeration, witness
  construction, bounded n=2/3 size<=2 search; writes `results.json`.
- `check_results.py` — independent re-derivation of witnesses and claims;
  reads `results.json`.
- `test_minimum_base.py` — 9 unittest tests.
- `results.json` — deterministic output (SHA-256
  `00ca3c93ac19459474976f12a34f3e152df56ae0f541b2e218cc741dad494bc0`,
  14,353 bytes; two consecutive runs byte-identical).

Run from this directory:

```bash
python3 minimum_base.py
python3 check_results.py
python3 -m unittest -v test_minimum_base.py
```

## Determinism check (2027-01-02)

The Wave-6 independent verification found that set-iteration order in
`derived_conflict_hereditary` could vary the `witness` example field between
runs. `minimum_base.py` now sorts conflict pairs and event names before
selecting the witness example. Two consecutive producer runs under different
`PYTHONHASHSEED` values (1 and 2) produced byte-identical `results.json`:
SHA-256 `00ca3c93ac19459474976f12a34f3e152df56ae0f541b2e218cc741dad494bc0`
(14,353 bytes). `check_results.py` passes and all 9 unittest tests pass. All
claims, counts, fibre sizes and base tables are unchanged; only the
deterministic witness-example selection was fixed.

Exact results reported by `results.json`:
- W1 `P_chain3 -> B_chain2`: connected proper ACF with event fibres [2,1]
  while configuration fibres over both nonempty base configurations have
  size 2 (the configuration-fibre invariance theorem instance).
- W2 `P_hub -> B_hub` (Wave-4 T7/R7): connected proper ACF with all event
  fibres 2 and configuration fibres 2 over every nonempty base
  configuration; weak-ACF base tables {3:1,4:3,5:4,6:5,7:3,8:1} and
  proper-poset tables {4:1,5:2,6:3,7:3,8:1}; B (4 events) and V (3 events)
  are both weak-prime bases, while the unique least-cardinality weak base
  has size 3.
- W3 `P_split -> B_hub`: 5-event ACF (unique minimum proper base size 4)
  that is weak-proper unlabelled but **not** labelled-proper and **not**
  history-surjective in the labelled setting; event fibre over `e` has size 2
  while configuration fibre over each nonempty base configuration has size 1.
- Bounded exhaustive search (declared scope): all unlabelled PES on n=2
  (10 families) and n=3 (523 families) with all configurations of size <= 2
  have a unique least-cardinality proper poset-ACF base (0 failures).  Full
  n=3 (size-3 configurations) and n=4 (size<=2) searches were
  resource-bounded and terminated; no claim beyond the searched class.

No physical, quantum-gravity, dimensional or novelty claim is made.
