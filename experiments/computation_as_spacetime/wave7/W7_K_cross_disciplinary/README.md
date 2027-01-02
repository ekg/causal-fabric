# W7-K cross-disciplinary finite lab

Exact deterministic stdlib laboratory for `notes/computation_as_spacetime/wave7/W7-K_cross_disciplinary_transfer.md`.

## Files

- `w7k_lab.py` — producer; writes `results.json` deterministically (`PYTHONHASHSEED` independent; no randomness/time imports).
- `results.json` — exact finite outputs and 15 producer checks.
- `tests/test_w7k_lab.py` — independent unittest checks (does not import the producer; recomputes selected finite facts and checks determinism).

## What it computes

1. **Observer-relative static recovery (`observer_bounds`).** One-bit record stored one bit cell per vertex; up to `f` known erasures; observer sees a radius-`r` ball. For each of 18 graphs of order 4–8, exact minimum difference-support size by exhaustive subset enumeration, for all-position observers, a designated observer, and a global observer. Viability condition: `|S ∩ B_r(p)| ≥ f+1` for every allowed observer position `p`; infeasible when a ball has fewer than `f+1` vertices. 108 rows.
2. **Asynchronous local repair, no global clock (`async_repair`).** Two `K_m` blocks joined by a 2-connector path.
   - `h` (threshold-2, carrier-proofing) on `K_{f+2}` with at most `f` concurrently blank nodes: exhaustive local-view closure for `f=1,2,3` (34/82/168 views, 0 bad), exhaustive invariant-state closure (9/56/299 states; 72/560/3588 updates, 0 bad), and explicit attack trace preserving pristine state.
   - `f_rep` (threshold-1, deferred blank) on `K4` (`f=3`): explicit carrier-ascent campaign, at most 3 concurrently blank nodes, corrupts block A from `1111` to `0000`; all erased nodes updated. Single-burst closure: 352 deletion sets, 2290 reachable update-interleaving states, 0 wrong-block states.
   - Clocked variant `Lc`: `f_rep` on `K4` with supplied global epoch and connector reset; exact reachable-state enumeration over all 176 per-epoch deletion sets (`|D|≤3`) yields only the pristine state for both orientations.
3. **Observer-relative crash/delay obstruction (`observer_crash_delay`).** Exact enumeration of all deterministic local machines with `S=1,2,3` states over `H=1,2,3,5` local steps: `2`, `64`, `5832` protocols per `(S,H)`, 0 satisfying the local crash-vs-delay detection task; global/detector/synchronous witnesses recorded.
4. **Viability / selection / differential persistence (`viability_selection_persistence`).** Variants `Z`, `L`, `H`, `Lc` with explicit cost vectors and viability table; cost-selection rule selects `L`; a 6-site cyclic deployment ecology with declared scripted disturbance and copying retention gives exact outcomes for `E_burst`, `E_carrier_all`, `E_carrier_site0_only` (all-L, all-H, one-H-seed).
5. **RAF boundary (`raf_boundary`).** Tiny declared catalytic reaction systems using Steel–Hordijk RAF/genRAF definitions: a 2-reaction CRS with unique maxRAF `{r1,r2}` and no genRAF; a 3-reaction contrast with max genRAF `{r0,r1,r2}`. Static mathematical boundary only; no biological claim.

## Commands

From `/home/erikg/causal-fabric`:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 experiments/computation_as_spacetime/wave7/W7_K_cross_disciplinary/w7k_lab.py
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s experiments/computation_as_spacetime/wave7/W7_K_cross_disciplinary/tests -p 'test_*.py' -v
```

## Recorded validation

- Producer: `all_checks_pass: True`, 15/15 checks.
- Tests: 7 passed (independent recomputation plus `PYTHONHASHSEED=1,2` byte-identical `results.json`).
- `results.json` SHA-256 `a48d1cdf5b28bedc2fc92c6ab6b1049bd05d1072848d4752f2248842d0596070`.
- Scope: finite models only (graphs ≤ 8 vertices; two-block gadgets ≤ 12 vertices; local protocols with ≤ 3 states and horizon ≤ 5). No infinite/asymptotic theorem, no physical/biological/agency/selection/novelty claim.
