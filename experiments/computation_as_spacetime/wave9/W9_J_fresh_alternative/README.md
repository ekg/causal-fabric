# W9-J lab — construction fabrics, antimatroid normal forms, finite valuation bound

*Wave-9 lane W9-J, fresh independent alternative. Deterministic, exact, Python
standard library only.*

## Files

- `fabric_lab.py` — producer: exhaustive full-antimatroid and poset
  enumeration for `n ≤ 4`; elementary-monotone normal-form realization checks;
  six exact multiset reaction-fabric examples (`E1`–`E6`); bounded tiny
  reaction-net census; writes `results.json`.
- `independent_check.py` — independently re-implements the enumerations
  (bitmask families; Floyd–Warshall posets), the reaction examples
  (`Counter`/tuple BFS), and the E5 generating-function count; compares against
  `results.json`; prints `INDEPENDENT CHECK PASSED`.
- `derivation_draft_pre_comparison.md` — timestamped 2027-01-02T07:37:30Z
  scratch record of the fresh derivation, written before reading the Wave-6/7/8
  synthesis or the living manuscript.
- `results.json` — deterministic output (no timestamps or environment data).
  SHA-256 `f2914a2f6bc4aaf62eea2575567da4d7c43b1ede3c9118cfbf599a4e86361b40`.

Script hashes:

- `fabric_lab.py`  `100896f30dad59fe9b7fae09a90997e23040bcab6c2d5fde9348a792653ee53f`
- `independent_check.py`  `d6427cfca31cf8361ede79a97f9cd4ff0e3104d60eac3a6c8cdbe9bcebc1db16`

## Commands

```bash
cd experiments/computation_as_spacetime/wave9/W9_J_fresh_alternative
python3 fabric_lab.py            # writes results.json; 28/28 checks
python3 independent_check.py     # 72/72 checks
sha256sum results.json
```

`python3 fabric_lab.py` is byte-deterministic; running it twice reproduces the
same `results.json` SHA-256.

## What is checked (exact, bounded)

1. Full accessible union-closed families on `n = 1,2,3,4`:
   `1, 3, 22, 485`; labeled posets and distinct downset families:
   `1, 3, 19, 219`. Intersection-closed antimatroids coincide exactly with
   downset families (`1, 3, 19, 219`); non-poset antimatroids:
   `0, 0, 3, 266`.
2. Every one of the 511 full antimatroids for `n ≤ 4` is realized by the
   elementary monotone normal-form fabric built from its own feasible sets
   (support-level fixed point `elementary_support_closure`).
3. Deletion-robust feasible sets: no poset antimatroid has one containing a
   non-primitive element (`n ≤ 4`); non-poset antimatroids with / without a
   robust non-primitive element: `n=3`: 3/0; `n=4`: 194/72.
4. Reaction examples:
   - `E1` `a+b → c` from `{a,b}`: `H = {{a,b},{c}}`; not a rooted antimatroid;
     synergy, irredundancy and spectator-free final `{c}` verified;
     valuation `(1,1) → 2` non-increasing.
   - `E2` poset downsets of `a<c, b<c`: `c` requires incomparable `a` and `b`;
     intersection-closed; parents retained (spectators); robust sets are
     primitive-only (`{a},{b},{a,b}`).
   - `E3` consumptive `a→a+x, x→y` from `{a}`: support family equals monotone
     `a→a+x, a→a+y`; rooted antimatroid at `{a}`. Consumption is support-level
     invisible under regeneration (multiplicities unbounded; support
     computation capped at 4 tokens per state, all four supports reached).
   - `E4` consumption of alternative branches blocks `d`; monotone hull
     (inputs retained) unlocks `d`: strict over-approximation, every `F`
     support dominated by a hull support.
   - `E5` `a+b → c`, valuation `(1,1,2)`: 2 reachable states; exact multiset
     bound `7` (generating function), all-ones binomial bound `10`.
   - `E6` balanced consumptive cycle `2a→a+b, 2b→b+a` from `{a:2,b:2}`:
     3 multiplicity states, single support `{a,b}` (rooted antimatroid),
     valuation non-increasing. Support-level semantics cannot see turnover.
5. Bounded tiny-net census: 17 candidate rules on `{a,b}` (inputs ≤ 1 token,
   outputs ≤ 2 tokens, total ≤ 3; includes monotone additions such as
   `a → a+b`), at most 2 rules, initial states `{a}`, `{a,b}`, state/token cap
   120. 308 nets total: 225 capped (excluded), 83 finite; 33 rooted-antimatroid
   (33/33 normal-form matches), 50 non-rooted; 0 rooted *effectively
   consumptive* in this tiny class (E6 lies outside it: its rules consume two
   tokens).

## What is NOT checked

- Antimatroid/poset enumeration is exhaustive only for `n ≤ 4`; `n = 5` was
  not run (unbounded search timed out of scope).
- The tiny-net census is bounded (`max_rules = 2`, unit rules, cap 120); it is
  not a classification of finite reaction networks.
- Theorems 1–5 are hand proofs (in the lane note); the lab certifies the finite
  instances above, not the general statements.
- E3/E4/E6 support computations use token/support caps or support-level fixed
  points as documented; no claim about general Petri-net reachability.
