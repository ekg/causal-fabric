# W8-A deterministic lab — constructional dependence as a second relation

Stdlib-only, deterministic, exact finite evidence for the Wave-8 lane W8-A
(`notes/computation_as_spacetime/wave8/W8-A_constructional_dependence.md`).
No third-party packages, no randomness, no time or hash-order dependence.

## Files

- `w8a_lab.py` — producer; writes `results.json`.
- `results.json` — exact finite output; SHA-256
  `81298092fec6f5bc48d943ec171c73f81c32536e8d91893c5821c4e628a72740`
  (two `PYTHONHASHSEED` runs byte-identical).
- `tests/test_w8a_lab.py` — independent `unittest` checker; does not import
  the producer, rebuilds codes, survivor-variation dependence, rigidity
  enumeration, staged damage campaigns, padding partitions, chromatic
  complexes, carried maps and refinement maps from their definitions.
- `README.md` — this file.

## Commands

```bash
cd experiments/computation_as_spacetime/wave8/W8_A_constructional_dependence
python3 w8a_lab.py results.json
python3 -m unittest discover -s tests -v
```

Producer: `checks: 56/56`, `all_checks_pass: true`. Independent tests: 8 tests,
`OK`.

## What is checked (exact finite facts only)

1. **Repair dependence `Dep_rho` (Part A).** Over three-block codes and the
   damage family of at most one erased block:
   - the 2-of-3 parity code `W = {(a,b,a^b)}` has `Dep(i) = S \ {i}` (K3) for
     every block;
   - the three-replica code over the same block alphabet/type-set size has
     `Dep(i) = empty` for every block;
   - **multi-block-damage counterexample to the unrestricted
     coordinate-injective claim:** for `S={0,1,2}`,
     `W={(0,0,0),(1,1,1)}` (every single-block projection injective) and
     `D={0,1}` with `j=2`, the survivors `(None,None,0)` and `(None,None,1)`
     agree outside `D U {j}=S` vacuously and repair block 0 differently, so
     `2 in Dep(0)` (`Dep={0:[2],1:[2],2:[]}` for the `D={0,1}` family). With
     only the single-block family `D={empty,{0},{1},{2}}`, `Dep` is empty; the
     `|D|<=1` hypothesis in Lemma 2.6(b) is load-bearing. Under all
     `|D|<=2` damage the same two-codeword replica code has `Dep=K3`.
2. **Small rigidity enumeration (Part B).**
   - All `70` four-element subsets of `{0,1}^3`: exactly `2` admit single-block
     erasure repair (the even and odd parity cosets), and both have `Dep = K3`.
   - All four two-codeword length-3 codes with single-erasure repair are
     coordinate-injective and have `Dep = empty`.
   - Both two-codeword length-2 codes with single-erasure repair have
     `Dep` a 2-cycle with degree `1` (no degree 2).
3. **Staged truncation (Part C).** Full binary tree depth 4 (16 leaves),
   two stages of two bits, six block roles, `16` damage patterns per
   configuration (at most one erased block per triple):
   - parity and replica fabrics have the same 16 observed types;
   - both repair every one of `16 x 16 = 256` configuration/damage pairs
     exactly;
   - parity final `Dep` is K3 inside each 3-block stage, with no cross-stage
     edges; replica final `Dep` is empty.
4. **Joint-checksum padding (Part D).** On `X = {0,1}^2`, `Theta = {0,1}`,
   `J(x,theta) = (x, theta, parity(x) xor theta)`:
   - `J` is injective, extends the old type, carries the fresh bit, and has
     the same image size as the parent;
   - the mixed coordinate depends on both old type and fresh bit;
   - `J` has **no** coordinate partition into old-determined and
     fresh-determined coordinates; the spectator presentation `F_B(x,theta) =
     (x,theta)` has exactly one (`{0,1}` old, `{2}` fresh).
5. **Task refinement preorder (Part E; W7-J testbed).** On the two-process
   binary input 4-cycle and its chromatic subdivision `Ch(C4)`:
   - carried maps: consensus `0/16`, quasi-consensus `3/16`, constant task
     `1/1`;
   - strict refinement chain consensus `<_ref` quasi-consensus `<_ref`
     constant (forward maps exist; reverse maps exhaustively absent);
   - W7-J same-full-edge tasks A/B on `Ch(edge)`: A `0/4`, B `1/4`, and
     `A <_ref B` strictly (`A -> B` one carried refinement, `B -> A` none).

## What the lab does NOT check

The lab does not compute Kolmogorov complexity, Martin-Lof randomness,
infinite branches, rates `iota`, or `GA^{∀∞∃}`. Those claims are symbolic and
inherited from W6-D/W7-F in the lane note. The lab does not prove the general
3-block rigidity theorem or the no-go theorems; it checks the finite
enumerations and witnesses that support them.

All claims are about declared finite codes, declared damage/repair maps, and
declared one-round chromatic complexes. No physical, geometric, quantum or
agency claim is made.
