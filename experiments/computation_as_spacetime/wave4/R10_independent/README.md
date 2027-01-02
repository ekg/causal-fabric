# R10 — Independent Wave-4 Oracle

*Wave-4 independent verifier lane. Stdlib only; no network; no edits outside this lane and `notes/computation_as_spacetime/wave4/R10_independent_oracle.md`.*

## What this is

A deliberately independent oracle for the Wave-4 core finite objects named in the brief and lab lanes:

1. configuration families, forcing, configuration-local order, closure profiles (`S2`, coherence, `T_bullet`), minimal forbidden sets and prime multiplicity `β(e)`;
2. uniform-rule generativity witnesses: all 256 elementary CA rules, structural rule counts, functional-graph orbit descriptors, known Rule-90/110 start cycles, finite-interface and finite-horizon bounds;
3. process/contextual sections: parity triangle, PR box, independent-bits control, and a 3-cycle process-composition cover (deterministic set-valued supports only);
4. repair bounds: exact-restoration record capacity `n ≤ 2^r − 1`, injective-record-map counts, repetition-code erasure injectivity;
5. covering views: rooted-view tuples vs iterative integer arc refinement, universal-cover classes of eight graphs, exact `C6→C3` / `C8→C4` coverings, and the 4-crown/8-element causal-fibration cover with rooted-past comparison;
6. factorization invariants: parity interface invariants `ord, β`, single-corner `E_5`, support-multiplicity join-loss identity, and the conflict-order/prime-multiplicity dictionary;
7. targeted cross-checks of the Wave-3 R8 baseline and any discovered Wave-4 sibling `results.json` files.

## Files

| File | Role |
|---|---|
| `core.py` | Algorithms only: implication-bits vs counterexample-scan forcing, subset-DP heredity, complete-past DP, all-clique coherence, intersection-state `T_bullet`, functional-graph decomposition, relational-join section solver, deletion-projection repair tests, rooted-view tuples/arc colors, partition/gluing/box certificates. |
| `run_all.py` | Builds deterministic `results.json` (sorted keys, indent 2, trailing newline, no floats); 14 theorem checks. |
| `crosscheck.py` | Targeted recomputation against `../*/results.json`; never writes to sibling lanes. |
| `tests/test_r10_independent.py` | Stdlib `unittest` suite (pytest-compatible through module path). |
| `results.json` | Exact generated results, 14/14 checks passed. |

## Deliberate algorithm differences from Wave-3 R8 and the analytic notes

- `S2` uses the extendable ≤2-subset characterization restricted to unions of subfamilies of `C` (not subfamily enumeration); coherence enumerates all cliques of the compatibility graph (not subfamilies); `T_bullet` uses a `(union, intersection)` state DP.
- Complete primes `[e]_x` use a bottom-up maximal-proper-subset DP rather than direct intersection scans; the two agree on every n=3 family.
- Uniform-rule dynamics uses full indegree-peeling functional-graph decomposition (cycle ids, basin distances) instead of Brent/orbit dictionaries, and classifies all 256 rules by exact orbit descriptors.
- Contextual sections use relational-join variable elimination, checked against explicit enumeration; `GF(2)` rank is a diagnostic only.
- Repair bounds use exhaustive surviving-set projection injectivity and falling-factorial counts.
- Covering views combine exact nested tuples with iterative integer arc colors; the causal-fibration check verifies monotonicity, uniform fibres, unique lower/upper lifts, and exact down-set canonicalization.
- Factorization box-cover numbers are certified by enumerating all boxes inside `E^π` (disjoint maximal boxes, or exact set-cover search for the non-disjoint single-corner case).

## Headline values

- Rooted families n=0..4: `1, 2, 8, 128, 32768`; hereditary `1, 2, 5, 19, 167`; active-all `1, 1, 5, 109, 32297`; forcing quotient distributions n=3 `{1:2,2:18,3:108}`, n=4 `{1:2,2:42,3:648,4:32076}`; 38/128 families have a local non-global order.
- Ternary conflict: `S2` and coherence fail, `T_bullet` holds, 0 poset+binary-conflict models over 19 × 8; Rensink: `S2` fails, literal minimal forbidden `{c}`, hereditary `{a,b,c}`, `β(c)=2`; unstable disjunctive: `T_bullet` fails, `β(c)=3` with prime `{c}` absent.
- 256 elementary rules: 64 reflection-symmetric, 16 complement-equivariant, 8 additive, 16 affine; distinct orbit descriptors n=3..6: `35, 80, 79, 84`; bijective rules `36, 8, 16, 6`. Start cycles reproduce R8: Rule 90 n5/n6/n7 `(1,3)/(1,2)/(1,7)`, Rule 110 n5/n6 `(5,1)/(2,9)`, all-ones `(1,1)`, rotation `(0,5)`, zero-fill `(5,1)`.
- Sections: parity 0, PR 0, control 4, process-cycle 0; all local supports nonempty and overlap marginals equal; parity and process-cycle are minimal 3-context unsat cores; GF(2) ranks 2/3 and 3/4.
- Repair: max `n` for r=1..6 is `1, 3, 7, 15, 31, 63`; injective record maps vanish one stage beyond; repetition code recoverable iff `n−k ≥ 1`.
- Covers: C3/C4/C6/C8 and K4/K33 share rooted-view classes at depths 0..6; C6→C3 and C8→C4 are 2-fold coverings; the 8-element cover of the 4-crown is a causal fibration with matching rooted pasts.
- Factorization: parity `ord = ⌈n/A⌉`, `β = 2^{⌈n/A⌉−1}` verified for n=3..6, A=1..3; single-corner `E_5` `(2,2)` at A=1 and `(1,1)` at A=2; join-loss identity `L_1=1` on the (3,3) incidence; parity E3 dictionary `join loss 4`, `ρ=3`, `β=1` for all six literals.

## Cross-checks

- Wave-3 R8 baseline: **104/104** exact comparisons pass (configuration counts/quotients, benchmark closure/prime/forcing data, conflict search, contextual counts/GF(2) ranks, covering view classes, finite-state start cycles, interface/horizon bounds).
- Wave-4 siblings discovered at build time and targeted: `R1_contextual_boundary` 2/2, `R2_replication` 6/6 (3 generic + 3 targeted), `R8_factorization` 32/32; total **40/40** Wave-4 checks pass. `R3_generativity_blind`, `R4_noports`, and `R7_conflict_coverings` were discovered but have no directly comparable oracle scalar keys (listed, not audited). Hashes of all discovered sibling JSONs are recorded; rerun `run_all` when siblings change.

## Reproduce

```bash
python3 -m experiments.computation_as_spacetime.wave4.R10_independent.run_all
python3 -m unittest discover -s experiments/computation_as_spacetime/wave4/R10_independent/tests -p 'test_*.py'
```

`results.json` is deterministic for fixed sibling JSONs (no floats, randomness or timestamps). Factorization at n=6, A=3 dominates the run (~4 s).

## Limits

- Finite instances only; no infinite-genericity or encoding-free theorem is proved here.
- Contextual sections are deterministic set-valued supports; operator-valued process matrices, OCB probabilities and probabilistic contextual models are out of scope (R1 covers those).
- GF(2) rank is an affine diagnostic for parity models, not a contextuality test.
- Elementary-CA rule numbering is standard (Wolfram 1983); the primary PDF exceeded the fetch size limit, so only search-level excerpt + agreement with R8 stored values supports it. No novelty is claimed for any standard object.
- Sibling cross-checks inspect only declared JSON fields; they do not audit sibling prose, code, or preregistrations.
