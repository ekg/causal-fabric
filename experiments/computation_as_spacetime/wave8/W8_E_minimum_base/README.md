# W8-E minimum-base lab

Stdlib-only, deterministic lab for
`notes/computation_as_spacetime/wave8/W8-E_minimum_base_classification.md`.

## Files

- `minimum_base_w8.py` — producer; writes `results.json`.
- `check_results.py` — independent re-derivation/checker; exits nonzero on any mismatch.
- `test_minimum_base_w8.py` — 11 unittest cases.
- `results.json` — exact finite outputs (deterministic, machine-written).
- `README.md` — this file.

## Commands (run from this directory; strict timeouts)

```bash
timeout 180 python3 minimum_base_w8.py
timeout 120 python3 check_results.py
timeout 120 python3 -m unittest -v test_minimum_base_w8.py
```

Observed in the W8-E pass (2027-01-02): producer ~9.8 s; two runs with
`PYTHONHASHSEED=1` and `PYTHONHASHSEED=2` byte-identical (`cmp` return 0);
`results.json` SHA-256
`fc8a26707484c88dceb88133f3542b32ae9c1485c88ebe4e02ee3c75da5942c9`;
`check_results.py` prints `ALL W8-E CHECKS PASSED`; 11 unittest tests pass
~0.26 s.

## Scope

Exact finite checks plus symbolic proofs in the note. Bounded pieces are
labelled:

- graph-PES ACF ↔ triangle-free connected graph-covering equivalence checked
  directly on all labelled connected triangle-free graphs with `n <= 4`
  (24 graphs, 303 partition instances, 0 mismatches);
- graph-PES minimum-base census on all labelled connected triangle-free graphs
  with `n <= 6` (3802 graphs, 735,980 partition instances, 0 graphs with
  non-unique least base; all are self-bases at this bound);
- prefix-antichain lemma checked on the four witnesses and on all 403 W7-E
  `n=3` one-local-order PES families (1968 histories, 0 violating pairs);
- infinite subdivision family machine-checked for `k = 0..4` (generic PES ACF
  condition A1–A4 up to `k=4` for map 1, `k<=2` for map 2; covering maps and
  arithmetic for all `k=0..4`). The all-`k` statements are symbolic proofs in
  the note, not finite checks.

No prior file is modified by this lane; no commit is made. No physical,
quantum-gravity, dimensional, selection or novelty claim is made.
