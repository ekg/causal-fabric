# W7-J fresh-alternative lab — local-view protocol complexes

Deterministic stdlib-only lab accompanying
`notes/computation_as_spacetime/wave7/W7-J_fresh_alternative.md`.

Run:

```
cd /home/erikg/causal-fabric
python3 experiments/computation_as_spacetime/wave7/W7_J_fresh_alternative/protocol_complex_lab.py
```

The script builds standard chromatic subdivisions of small chromatic complexes,
computes exact rational simplicial homology (Betti numbers via Gaussian
elimination over `Fraction`), and exhaustively enumerates colour-preserving
vertexwise-carrier maps for the declared small cases.

Checks (exit code 0 iff all pass):

1. `Ch(T)` for a 2-simplex `T`: f-vector `(12,24,13)`, connected, contractible.
2. Two-process binary consensus on the 4-cycle input: `Ch(C4)` f-vector `(12,12)`,
   connected with Betti `(1,1)`; output complex disconnected; 0 carried maps
   among 16 candidates.
3. Positive control: quasi-consensus on the same input/model; 3 carried maps
   among the same 16 candidates.
4. Three-process 2-set agreement on the fixed distinct-input 2-simplex `T`:
   `O_T` f-vector `(9,27,21)`, Betti `(1,1,3)`; boundary loop `gamma` is a
   non-boundary 1-cycle generating `H_1(O_T)`; all nine two-name/two-value
   4-cycles are boundaries; 0 carried maps among 1728 candidates.
5. Local-to-global witness: every proper 1-face of `T` has nonempty restricted
   fiber (`4/4` maps each) while the full `T` has none.
6. Face-structure witness: two tasks on the fixed mixed edge with the same
   full-edge allowed outputs; Task A has 0/4 carried maps, Task B has 1/4.
7. Two-round subdivisions preserve Betti numbers: `Ch^2(C4)` `(1,1)`,
   `Ch^2(T)` `(1,0,0)`.

Primary-source definitions/theorems used are recorded in the note's source
ledger (Herlihy–Shavit 1999; Herlihy–Kozlov–Rajsbaum 2013; Kozlov 2014).
No external packages, no randomness, no network access.
