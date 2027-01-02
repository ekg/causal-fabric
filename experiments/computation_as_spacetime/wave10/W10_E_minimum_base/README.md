# W10-E lab — typed 2-truncated PES minimum bases

Stdlib-only deterministic lab for
`notes/computation_as_spacetime/wave10/W10-E_minimum_base_general.md`.

Files:
- `minimum_base_w10.py` — producer; writes `results.json` (no arguments).
- `check_results.py` — independent re-derivation / checker; does not import the producer.
- `test_minimum_base_w10.py` — 7 unittest cases.
- `results.json` — deterministic output (`PYTHONHASHSEED=1/2` byte-identical).

Run from this directory:

```bash
timeout 180 python3 minimum_base_w10.py
timeout 120 python3 check_results.py
timeout 120 python3 -m unittest -v test_minimum_base_w10.py
```

Scope: finite saturated 2-truncated PES (all configurations size ≤2; all
singletons present) = triangle-free graph with each edge typed antichain / u<v /
v<u. ACFs are exactly type-preserving graph coverings. The family uses the
W7-E/W8-E 16-event graph `W_prime`, its V4 deck group, four non-reversing edge
orbits and one reversing orbit (forced antichain), and subdivision length
`2^k`, `k=0..2`, `m=0..4` in the lab; symbolic statements for all `k>=0` are
in the note (not finite-check claims). No prior file edited; no commit.
