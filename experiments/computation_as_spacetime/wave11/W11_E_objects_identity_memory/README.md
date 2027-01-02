# W11-E lab — objects, identity and memory as derived intervention phenomena

Exact stdlib-only finite model accompanying `notes/computation_as_spacetime/wave11/W11-E_objects_identity_memory.md`.

## World `W4`

Four sites `0,1,2,3` carrying bits. Local asynchronous rules (no scheduler, no global clock):
`copy(i->j)` and `cnot(i->j)` for adjacent `i,j` (write `j := i` or `j := 1-i`), and `flip(i)`.
State space has exactly `2^4 = 16` states; all reachability and relations are computed by exact fixpoint/BFS.

Code families: repetition `A_b = bbbb`, alternating/dual-rail `B_b = b (1-b) b (1-b)`.
Declared damage classes: single-site zero (`x_i:=0`) and single-site flip (`x_i:=1-x_i`).

## What is checked

* Behaviour table: with readout `x_0`, the states `1111`, `1010`, `1000` have identical baseline plus all
  eight immediate single-site damage readouts; `0000` and `0101` likewise.
* Repair closure under rule sets `R_copy` and `R_copy+cnot` with explicit target predicates:
  - encoding-specific same-codeword targets (`{1111}` for `A_1`, `{1010}` for `B_1`): `1111` copy-repairable;
    `1010` only with cnot; single-site `1000` not copy-repairable but cnot-repairable; homogeneous type
    `H={0000,1111}` copy-repairable;
  - logical-bit targets (`tau_bit1 = {1111,1010}`, `tau_bit0 = {0000,0101}`): both `A_1` and `B_1` are
    single-site repairable under `R_copy` and `R_copy+cnot` (damaged `1010` can reach `1111`).
  Both variants are recorded in `results.json`; the target predicate is part of the declared module.
* Encoding conversion: `A_b <-> B_b` reachable by local `copy`/`cnot` events.
* Replacement: `1100 -> 1110 -> 1111`, then external zeroing of sites `{0,1}` gives `0011` (disjoint support
  of the pair type); `1111` has two disjoint pair realizations swapped by the reflection automorphism.
* Memory across the cut `L={0,1} | R={2,3}`: decoded relation `{(0,0),(1,1)}` when frozen and under copy-only
  continuation for `A`; copy-only erases `B`; full local dynamics and one-sided noise erase `A`; `A` raw
  representation differs from `B` while the decoded frozen relation agrees.
* Memory without a repair-closed local object (single sites `{0}`, `{2}`, frozen).
* Causal separation: dependency DAG of a witness history has pre-cut chain `0->1->2->3` and post-cut events at
  `L` and `R` with no directed path between them.
* Scale: componentwise `(x_0,x_2)` preserves memory; pair-equality `(x_0==x_1, x_2==x_3)` destroys it;
  non-componentwise `(x_0, x_0 & x_2)` creates apparent dependence from a product relation.
* Finite exhaustive check of the componentwise image-of-product theorem over all nonempty relations on `{0,1}^2`.

## Commands

Run from this directory:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 w11e_lab.py        # writes results.json
PYTHONDONTWRITEBYTECODE=1 python3 check_results.py   # independent checker (does not import producer)
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v test_w11e.py
sha256sum results.json
```

Scope: exact finite model only; no claim about all worlds, all rule sets, infinite fabrics or physical geometry.
