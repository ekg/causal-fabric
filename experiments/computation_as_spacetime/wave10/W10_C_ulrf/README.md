# W10-C lab — Petri net/VASS ω-language boundary (stdlib only)

This directory contains the deterministic finite lab for Wave-10 lane W10-C.
It supports the boundary/classification note
`notes/computation_as_spacetime/wave10/W10-C_ulrf_positive_or_boundary.md`.

## Files

- `w10c_ulrf.py` — deterministic producer (Python stdlib; sorted JSON; no external deps).
- `tables/V1_petri.json` — W9-B `V_1` Petri net: places `q,A,B`, initial `(1,0,0)`,
  transitions `a:(1,0,0)->(1,1,0)`, `b:(1,1,0)->(1,0,1)`, `c:(1,0,1)->(1,0,0)`.
- `tables/Buchi_example.json` — small one-counter VASS with control states `s,f`,
  accepting `f`; transitions `a:s->s (+1)`, `b:s->f (0)`, `c:f->f (+1)`.
- `results.json` — producer output (hashes of tables and check results).
- `tests/test_w10c_ulrf.py` — independent checker (re-implements stepping from JSON,
  does not import the producer).

## Run

```bash
cd experiments/computation_as_spacetime/wave10/W10_C_ulrf
python3 w10c_ulrf.py
python3 -m unittest discover -s tests -v
```

## What is checked (finite diagnostics only)

- `V_1` invariant `marking = (1, #a-#b, #b-#c)` for all fireable words to length 8;
  fireable counts `[1,1,2,4,9,21,51,127,323]`.
- `Pref(L(V_1)) cap a^*b^*c^* == {a^p b^q c^r : p>=q>=r}` for all `0<=p,q,r<=4`.
- Every fireable word of length `<=5` extends to an infinite fireable run.
- `a^20`, `(ab)^20`, `(abc)^24` are fireable periodic runs.
- Pumping diagnostic for `{a^p b^q c^r:p>=q>=r}` at `N=5,6`: all decompositions of
  `a^N b^N c^N` with `|vxy|<=N`, `|vy|>=1` fail pumping at `i=0` or `i=2`.
- Control-state Büchi Dickson pump in `Buchi_example`: pair `(f,5)<=(f,6)`,
  block `c` replayed 10 times visiting `f` each time.
- `V_1` Dickson replay along `(ab)^20`: pair `(1,0,0)<=(1,0,1)`, block `ab`
  replayed 10 times ending at `(1,0,11)`.

## Non-claims and limits

- No positive `GA^{∀∞∃}` ULRF table is constructed or verified here.
- Non-ω-context-freeness of `L(V_1)`, Dickson's lemma, closedness, and the general
  Büchi/generalized-Büchi pump theorem are symbolic proofs in the note; only finite
  diagnostics are computed.
- No Kolmogorov complexity, randomness, infinite-branch property, or universality is
  machine-checked. `V_1` and `Buchi_example` are negative/boundary witnesses, not
  positive-rate evidence.
- No physical, geometric, quantum, or agency interpretation is claimed.
