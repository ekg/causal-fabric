# W6-C — Uniform-rule geometry, binary erasure redundancy and repeated-fault hardening

**Wave 6, Computation as Spacetime.** Self-contained, deterministic, stdlib-only
lab. Evidence: `[E]` exact finite computations produced here; `[H]` exact
enumeration or elementary proof; `[P]`/`[R]` external sources read/recorded in
the companion note; `[I]` inherited from prior internal notes. No physical,
curvature, quantum-gravity or novelty claim; low diameter is not dimension.

## Question

Under one fixed bounded symmetric uniform local rule and explicit supplied
metrics/tasks: (i) what are the exact binary erasure redundancy regimes for
`f>=2`, linear vs nonlinear? (ii) can T13-C/R14 blocks be hardened against
repeated/adaptive per-epoch faults? (iii) does repeated-fault repair plus
capacity growth asymptotically force a global geometry?

## Files

- `w6c_uniform_geometry.py` — producer; `python3 ...py` regenerates `results.json`.
- `tests/test_w6c_uniform_geometry.py` — 13 independent `unittest` checks (does
  not import the producer); `python3 -m unittest <file> -v`.
- `results.json` — full exact evidence: rule truth tables/hashes, code
  constructions, Hamming/GV/BCH bounds, BFS extinction depths, hardened one-step
  closure counts, carrier base/blow-up metrics and repeated campaign logs.

## What the lab computes (all exact integers / Fractions)

### A. Coding constructions and bounds

- Shortened Hamming parity-check constructions for lengths `1..16`; extended
  Hamming parameter checks; exhaustive enumeration of `[7,4,3]` and `[8,4,4]`.
- Explicit Z4 octacode (generator matrix from Error Correction Zoo Octacode)
  under the Gray map, verified exhaustively:
  - Nordstrom–Robinson `(16,256,6)`, nonlinear witness recorded;
  - punctured `(15,256,5)` (distance 5);
  - shortened `(15,128,6)` and `(14,64,6)`.
- Exact Hamming-bound exclusions showing no code (linear or nonlinear) of size
  256 exists at length `<=14` with `d=5` (max bound 154), or length `<=15` with
  `d=6` via the parity relation; hence
  `r_nonlin(8,4)=7` (punctured NR at `m=15`) and `r_nonlin(8,5)=8` (NR at
  `m=16`). Linear values 8 and 9 are recorded from `codetables.de` queries:
  no `[15,8,5]` / `[16,8,6]`, while `[16,8,5]` / `[17,8,6]` exist.
- Exact f=2/f=3 integer-bit redundancy tables for `n=1..64` from the formulas
  `r(n,2)=min{r: n<=2^r-1-r}`, `r(n,3)=1+r(n,2)`; integer Hamming lower,
  Singleton, BCH+parity upper and Gilbert–Varshamov upper tables for
  `n in {8,16,32,64}`, `f=1..6`.

### B. Repeated/adaptive fault games

- Rule `f_rep` (the corrected T13-C/R14 rule; truth-table SHA-256
  `3f4c5776…`, 4^5 entries, symmetric, bits persist, inert never copies): exact
  BFS over pre-attack layer states on `P4,P5,P6,C4,C5,C6,C7,Star5,K4,K5` for
  `f=1,2,3`. Shortest extinction depths are exact (finite gadgets only):
  - paths: `f=1` survives, `f=2` extinct in `m-1` epochs, `f=3` in the tested
    cases;
  - cycles: `f<=2` survives, `f=3` extinct (e.g. `C4` depth 2, `C7` depth 5);
  - `Star5`: `f=1` survives, `f=2` extinct depth 4;
  - `K4`,`K5`: survive `f=3` under threshold-1 `f_rep`.
- Hardened rule `h` (threshold 2: a blank with `>=2` bit-valued neighbours
  copies their majority, otherwise becomes inert; truth-table SHA-256
  `d46f0f9e…`, 4^6 entries, symmetric): exact one-step closure from pristine
  `K_{f+2}` blocks with `0..f+2` inert connectors attached to distinct block
  vertices, for `f=1,2,3`. All deletion subsets of size `<=f` return pristine;
  `bad_transitions=0` in every case.

### C. Matched carriers at `f=3` (K5 blocks, `Delta=5`, rule `h`)

Five base skeletons on 16 block sites — path16, cycle16, torus `C4xC4` (same as
`Q4`), heap binary tree16, deterministic random 4-regular16 (seed recorded) —
are blown up: each site becomes a K5 block; each base edge becomes a length-3
path through two inert connector vertices, using a distinct block port per
incidence.

Exact finite results:

| carrier | base N | base diam | exact sep β=2/3 | exact doubl. s1 | blow-up N | blow-up diam | mean ball r2 | anchor ecc. to blocks | 12-epoch campaign |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| path16 | 16 | 15 | 1 | 2 | 110 | 61 | 82/11 | 60 | pass |
| cycle16 | 16 | 8 | 2 | 2 | 112 | 33 | 53/7 | 32 | pass |
| torus4x4 | 16 | 4 | 5 | 3 | 144 | 17 | 9 | 16 | pass |
| heap_tree16 | 16 | 7 | 1 | 3 | 110 | 29 | 82/11 | 16 | pass |
| random4_16 | 16 | 3 | 4 | 4 | 144 | 15 | 9 | 12 | pass |

All blow-ups satisfy: each block is K5; block vertices have at most one
external edge; every connector is adjacent to at most one block vertex; blocks
are pairwise at graph distance `>=3`; max degree 5; connected. The repeated
campaign (12 epochs, per-epoch budget 3, attacks on block cells and connectors,
alternating record bits) decodes at every attacked layer and restores the
pristine state after every update on all five carriers. The finite doubling
bounds for blow-ups are greedy upper / packing lower (`3–5` / `2`); they are
finite proxies only and do not establish asymptotic doubling dimensions.

`t13_b_necessary_checks` verifies for `n=16`, `f=3`:
`r_2(16,3)=6`, required cone size `>=22`, degree lower bound radius `2`, and
`anchor_ecc >= 2` on every carrier.

## Scope and residual risks

Finite windows only (`n=16` block carriers; gadget state spaces exact for the
stated small graphs). Asymptotic claims (non-forcing blow-up families, tree
doubling unboundedness, diameter exponents) are proved analytically in the
companion note, not inferred from this lab. Random 4-regular base is one
deterministic graph at `n=16`; no asymptotic expander claim is made from it.
The K5 block template is supplied by the interface; carriers are block
blow-ups, not arbitrary bounded-degree graphs. The graph metric is supplied,
not derived from the rule. Exact `r_2(n,f)` for `f>=4` is not known in general.

## Reproduce

```bash
cd /home/erikg/causal-fabric
python3 experiments/computation_as_spacetime/wave6/W6_C_uniform_geometry/w6c_uniform_geometry.py
python3 -m unittest experiments/computation_as_spacetime/wave6/W6_C_uniform_geometry/tests/test_w6c_uniform_geometry.py -v
```
