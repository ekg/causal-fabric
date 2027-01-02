# W7-E — Minimum base / properness separation laboratory

Stdlib-only, deterministic lab accompanying
`notes/computation_as_spacetime/wave7/W7-E_minimum_base.md`.

Carrier: finite poset event structures (Baldan–Raffaetà Def. 1–2 p. 4) and
graph PES `G(Γ)` (configurations: empty, singletons, edges).  A graph PES is
coherent iff `Γ` is triangle-free; a triangle 1-skeleton is refuted here.

Files:
- `minimum_base_w7.py` — definitions, exact witnesses and bounded completed
  n=3 one-order-per-event-set search; writes `results.json`.
- `check_results.py` — independent re-derivation of the witness claims.
- `test_minimum_base_w7.py` — 9 unittest cases.
- `results.json` — deterministic output.

Run from this directory (strict timeouts):

```bash
timeout 120 python3 minimum_base_w7.py
timeout 60  python3 check_results.py
timeout 120 python3 -m unittest -v test_minimum_base_w7.py
```

Key exact objects:
- `witness_sep` (8 events): labelled weak proper/history-surjective but not
  strong proper (history multiplicities 2 vs 1).
- `witness_split` (5 events): prime rooted source, unlabelled strong proper
  but not labelled weak proper/labelled history-surjective; target non-prime.
- `witness_prime16` (16 events): prime conflict fabric with two non-isomorphic
  prime minimum ACF bases of size 8, both strong proper and history-surjective
  (with constant labels); no base of size <8 by degree-multiplicity parity.
- `witness_hex_failed_candidate` (12 events): graph-cover collision rejected
  because the triangular-prism 1-skeleton PES is incoherent.
- `bounded_search_n3_oneorder`: 403 completed families, 0 non-unique minimum
  bases; `incomplete_searches` records the supervisor-terminated n=4 search.
