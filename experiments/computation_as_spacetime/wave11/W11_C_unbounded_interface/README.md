# W11-C lab — finite-seed retaining term-grammar closure (budget-indexed roles, not semantic novelty)

Stdlib-only, deterministic lab supporting `notes/computation_as_spacetime/wave11/W11-C_unbounded_interface_growth.md`.

**Scope qualification.** This is a finite-seed **retaining term-grammar closure** over the supplied constructor basis `{e,s,p}`: every firing retains its inputs and increases token count by one (unbounded token-count/retention cost), the reachable types are the free term algebra over the supplied basis, fixed interface budget `b` caps roles at `q_b`, and deleting both seed leaves is a two-token absorbing failure. It is not semantic novelty at a fixed budget, not an anti-spectator witness, and not a W10-B/W10-J escape; its trace is computable (fails `¬Comp`/`Nov`).

## World

- Types: finite terms over one leaf `e`, unary wrapper `s` and ordered binary pair `p`:
  `e`, `s(t)`, `p(a,b)`.
- Seed: `{e: 2}` (two leaf tokens). Supplied constructor basis `{e, s, p}`; no other supplied types, names, oracle or stream.
- Fixed finite local rule schema (retains all inputs, adds one wrapper; unbounded token count/retention cost):
  - `s(x): x -> x + s(x)`
  - `p(x,y): x + y -> x + y + p(x,y)`
- Size = number of constructor nodes; every term has a derivation in at most `size` firings
  (retention can allow shorter derivations by sharing a retained token).
- Interface budget `b`: truncation `trunc(t,b)` shows nodes at depth `< b` from the root,
  replaces deeper nodes by `?`; `b=0` sees nothing (`?`).

## Files

- `w11c_lab.py`: producer; enumerates all terms up to size `N=4` (121 terms), constructs a
  full closure state from the seed, computes truncation profiles and exact cap `q_b`,
  verifies witness pairs `u_b = s^{b-1}(p(e,e))`, `v_b = s^{b-1}(p(s(e),e))`
  (`trunc_b` equal, `trunc_{b+1}` distinct), checks single-token deletion repair
  (planner for `N=4`; exact BFS for `N=2`), external-atom negative control, writes `results.json`.
- `check_w11c.py`: independent checker (does not import producer); re-generates terms by
  iterative closure, recomputes profiles/caps/witnesses/BFS/size bounds/digest; 43 checks.
- `test_w11c.py`: 6 stdlib `unittest` tests.
- `results.json`: deterministic output with canonical SHA-256 digest.

## Commands

```bash
cd experiments/computation_as_spacetime/wave11/W11_C_unbounded_interface
python3 w11c_lab.py results.json
python3 check_w11c.py results.json
python3 -m unittest -v test_w11c.py
```

## Observed (this pass)

- Closure counts by size `[1,2,6,22,90]`, total `121` terms up to size 4; matches the
  recurrence `a_n = a_{n-1} + sum_{i+j=n-1} a_i a_j` (large Schröder numbers, OEIS A006318).
- Full closure state reachable from `{e:2}` in `122` firings, `124` tokens, `2` leaves;
  all 121 types present.
- Distinct truncation profiles for `b=0..5`: `[1,3,13,67,121,121]`; caps
  `q_0..q_5 = [1,3,13,183,33673,1133904603]` with `q_b = 1+q_{b-1}+q_{b-1}^2`.
  `b=1` and `b=2` attain the cap exactly (`3` and `13`); `b=4` separates all 121 terms.
- New classes added by raising budget: `[2,10,54,54,0]` for `b=0..4`.
- Witness pairs for `b=1,2,3` verified: sizes `(b, b+1)`, equal at budget `b`, distinct at
  `b+1`; minimum distinguishing budget `b+1`.
- Repair: all `121` single-token deletions from the full closure state repaired (`N=4`,
  max `2` firings, total `122`); exact BFS for `N=2` (9 types) reaches target after every
  deletion (leaf deletion already target; all others 1 step).
- External control: no fresh atom `a_0,a_1,a_2` occurs in the closure; all terms are
  endogenously derivable.
- `results.json` canonical digest: `7d21fb99ecfcd546243768b480afeff677990d9a928616444f6ad035bd0e2f3b` (file SHA-256 `d7944b0a442bde39e65909e8e805dffd9c11910f28361991e6e0b97cddc0e7ee`).

## Limits

Retention/non-conservation is load-bearing (each firing adds one token); fixed-budget roles are capped at `q_b`; `{e,s,p}` is supplied; two-token (both-leaf) deletion is absorbing; the trace is computable and not an anti-spectator/W10-B escape. Finite enumerations (`N=4`, and BFS at `N=2`) certify finite facts only. Unbounded claims
(infinitely many distinct types; unbounded profile count `q_b`; witness pairs for all `b`;
repair for all `N`) are symbolic inductions proved in the note, not finite checks. No
Kolmogorov-complexity value, randomness, physical, spacetime, dimension or selection claim
is computed or made.
