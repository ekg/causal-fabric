# Lane 8 — Round 7B: Lean SLP expansion/query certificates

**Status labels:** `proved`, `independently reproduced`, `numerically supported`,
`conjectural`, `refuted`. Everything in this lane is checked by Lean 4.37.1
core only (no Mathlib); the test also probes axiom dependencies and rejects
`sorryAx`.

## 0. Objective and short answer

Formalize a narrow exact compressed-query theorem from Round 6
(`R6QB-01`/`R6QB-02`) rather than widen to the broader clock-free or
nonlinear-rule programme. The lane formalizes the **one-dimensional
binary-concatenation SLP expansion and point-query bound**, plus the tight
self-concatenation chain witness.

**Result (proved in Lean):**

1. Every well-formed `g`-node 1-D SLP (hash-consed node records with stored
   lengths, `g >= 1`) has expansion length `N <= 2^(g-1)`.
2. Every valid point query on such an SLP returns the actual expanded bit and
   inspects at most `g` node records.
3. The `g`-node self-concatenation chain has `N = 2^(g-1)` exactly, and every
   valid point query inspects exactly `g` node records (tightness).
4. Concrete `g = 9` instance: 9 nodes expand to 256 cells and every valid
   query inspects 9 nodes.

## 1. Model and assumptions

- A node is `SNode g` with fields `len : Nat` (declared expansion length) and
  `kind : SNodeKind g` (`atom b` or `cat l r` with `l, r : Fin g`).
- `WellFormed nodes` requires: atom nodes have `len = 1`; cat nodes reference
  strictly earlier indices `l < i` and `r < i`; cat `len` is the sum of child
  lengths.
- `SLP` bundles `g`, a proof `0 < g`, `nodes : Fin g → SNode g`, and
  well-formedness. Root is node `g - 1`.
- Expansion `SLP.expand` is `expandFuel S.nodes S.g S.root`, defined by bounded
  recursion on fuel; query `SLP.query` descends using stored child lengths and
  returns `Option (Bool × Nat)` where the `Nat` counts every inspected node
  record including the terminal leaf.
- No imports are used; the file is self-contained Lean 4 core.

## 2. Theorem inventory (24 declared theorems)

Main entry points:

- `ContextualProofs.Round7B.SLP.expand_length_le` —
  `S.expand.length <= 2 ^ (S.g - 1)`.
- `ContextualProofs.Round7B.SLP.query_result` — for every valid position,
  `∃ visits, S.query pos = some (S.expand[pos], visits) ∧ visits <= S.g`.
- `ContextualProofs.Round7B.slp_expansion_query_bound` — bundled form of both.
- `ContextualProofs.Round7B.chainSLP_expansion_query_tight` —
  chain length equality `2^(g-1)` plus every valid query returning
  `(expand[pos], g)` with exactly `g` visits.
- `ContextualProofs.Round7B.chainSLP_example_g9` — concrete `g = 9`, `N = 256`,
  visits `= 9`.

Supporting results:

- `SLP.root_val`, `expandFuel_atom`, `expandFuel_cat`;
- `two_pow_eq_add_prev`, `pow_add_le_pow_of_lt`;
- `expandFuel_length_eq_len`, `expandFuel_length_le_pow`;
- `queryFuel_visits_le`, `queryFuel_correct`;
- `chainPrev_val`, `chainPrev_lt`, `chainNodes_len`, `chain_wellFormed`,
  `chainSLP_root_lt`, `expandFuel_chainNodes`, `chainSLP_expand_replicate`,
  `chainSLP_expand_length`, `queryFuel_chainNodes_exact`,
  `chainSLP_query_exact`.

The exact names are discovered and `#check`ed by
`tests/test_round7b_lean.py`; main theorems are additionally probed with
`#print axioms` and use only `propext`, `Classical.choice`, and `Quot.sound`
(no `sorryAx`).

## 3. Relation to Round 6 and baselines

The formal statements instantiate Round-6 query-bound claim `R6QB-01`
(expansion size bound, depth/query bound, tight chain) in the declared 1-D
node-record model. The proof is direct induction on node index with the
binary-concatenation inequality; the tightness witness is the same doubling
chain used in the exact Python certificate (`g=12`, `N=2048`) and matches the
`g=9`, `N=256` row shape.

The separate 2-D grammar bound (`A <= 2^(g-1)`), the pointer-model lower bound
over all query algorithms, balancing, and CA-specific additive formulas remain
outside this Lean file. No claim about asymptotic speedup, physical wiring
cost, or nonlinear CA prediction is made.

## 4. Strongest objection and limitations

- **Narrow model.** The formalization fixes the 1-D binary-concatenation SLP
  model, node-record inspection cost, and stored-length metadata. It does not
  formalize the 2-D grammar or rule-90 algebraic shortcut.
- **Upper bound / correctness, not a lower bound over algorithms.** `visits <= g`
  is a bound for the declared descent algorithm using fuel `g`; just like
  Round 6, preprocessing, balancing, caching, or algebraic shortcuts could beat
  it outside this model.
- **Lake target integration.** Lane 8 owns only `proofs/lean/Round7B.lean`,
  `proofs/lean/round7b/`, and `tests/test_round7b_lean.py`; no
  `[[lean_lib]] Round7B` target was added to `proofs/lean/lakefile.toml`.
  The test compiles with `lake env lean Round7B.lean` (or `lake build
  Round7B` if an integration step adds the target). `lake build Round5` still
  passes.

## 5. Reproduction

From the repository root:

```bash
python3 -m pytest -q tests/test_round7b_lean.py
```

Direct compilation from `proofs/lean/`:

```bash
lake env lean Round7B.lean
```

Existing Lean build sanity check (unchanged):

```bash
lake build Round5
```

All three pass; the pytest checker runs 3 tests (build, no-Mathlib/no-sorry
source check, theorem-name/axiom probe) in about 1.4–2.7 s.

## 6. Next experiment

If the coordinator wants a Lake library target, integrate
`proofs/lean/Round7B.lean` into `lakefile.toml` (and `defaultTargets`) and
rerun `python3 -m pytest -q tests/test_round7b_lean.py`. For additional
coverage, the next narrow formal target would be either the 2-D `hcat`/`vcat`
area bound or the Rule-90 cyclic binomial formula; both are independent of the
1-D proof completed here.
