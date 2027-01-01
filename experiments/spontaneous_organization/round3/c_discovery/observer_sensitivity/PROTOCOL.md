# C7 — Observer sensitivity protocol (Round 3, Program C)

*Post-hoc sensitivity audit; not a preregistration of Round 2 and not an
independent-team replication. Design declared after reading the committed
Round 2 C2 results; all observer variants and probes are fixed in code and
reproduced by `run_all.py`.*

## Scope

- **Source worlds (existing, unmodified):** Round 2 C2
  `experiments/spontaneous_organization/round2/c_autonomous_discovery/c2_blinded_observer_evaluator/data/`
  finite homogeneous worlds: 180 total, 48 train + 132 query, binary sites,
  `n in {5,6,7,8}`, supplied vertex-transitive fabrics, deterministic total
  one-site transition tables.
- **Read-only discipline:** no file under `round2/` is written or modified;
  public input and private truth SHA-256 are recorded in
  `data/commitment.json` and `data/validation.json`.
- **Not in scope:** C1 pair-kernel cards and C4 trajectory worlds are not
  re-observed here; infinite/asymptotic limits; self-generated connectivity;
  physical/quantum/gravity/agency/selection claims.

## Public-only observer variants

One pure module `c7_observers.py` computes all variants from public
transition-table worlds only; `observer_cli.py` is an isolated CLI wrapper that
reads only the supplied public queries JSON.

1. **Exact procedures (same primary definitions, four algorithms):**
   Tarjan SCCs; iterative Kosaraju-Sharir SCCs; Boolean-closure mutual
   reachability (Warshall bitsets); reachability-characterization terminal
   classes. All filter closed terminal classes and compute the C2 profile
   (`core`, `union`, active counts, persistent/generative/recurrent/class).
2. **Alternative definitions/features (same terminal classes):** C2's nine
   persistence and seven generativity variants; plus majority core,
   all-terminal intersection core, two-core-terminal-class, reachable-cycle
   activity, union support > initial, reachable max > initial, and
   `>= initial+2` variants. Core-threshold sweep `t=0..8`.
3. **Impoverished observers:**
   - bounded depth `h=0..6` and full max depth (edges leaving depth window dropped);
   - action-blind union (forget action labels, merge all transitions);
   - action-prefix `k=1,2,3`; single-action observers for every action;
   - site-prefix projections `k=1,2,4` and full `k=n`; all size-2 site subsets
     (`132 x sum C(n,2) = 2946` subsets) checking best-case/worst-case matches
     and action-wise strong lumpability;
   - active-count (Hamming weight) projection with terminal weight classes;
   - initial-index-oblivious profile (declared default `initial_active=0`);
   - graph-only profile using transition graph structure and no state bits.
4. **Surface-feature baselines (train labels as public training signal):**
   train-majority, 5-field C2 descriptor majority lookup, 1-NN on those five
   fields, 1-NN/3-NN on 18 public surface features (self-loop counts,
   successor counts, fractions, etc.), best single-feature stump, and depth-2
   greedy threshold tree. Query labels are used only for scoring. Also
   descriptor-group conflict counts, oracle group-majority ceilings, and
   train-descriptor provenance lookup (diagnostic leakage ceilings).

## Blinding, commitment and leakage probes

- `run_all.py` reads only public files first, computes the pure bundle, writes
  `data/pure_predictions.json` and `data/commitment.json`, runs isolated
  `python3 -I observer_cli.py` in an empty temp dir containing only
  `c7_observers.py`, `observer_cli.py`, and `queries.json`, and only then reads
  `private/truth.json` for scoring.
- Probes: provenance-token/key-contract scan; decoy metadata injection
  (static / true / wrong, all 132 worlds); ID salt + file-order reversal;
  state-order/action-order/site-coordinate relabeling; exact duplicate-table
  transfer and truth-consistency; AST source audit; isolated sandbox
  reproduction (including a decoy-metadata sandbox).
- **Pass criteria:** primary exact vs committed truth; all procedures equal;
  full-site and max-depth controls exact; action-union exact; graph-only and
  initial-oblivious structural fields exact; decoys ignored; ID/order and
  relabeling blind; sandbox hash matches commitment; public token scan clean;
  static source audit clean.

## Metrics and interpretation

Exact field/world match counts, exact flip counts against C2's committed
primary labels, classification accuracy on the 132 query worlds, descriptor
conflict counts, and provenance/leakage accuracy ceilings. Counts of tests,
checks, rules or probes are validation scaffolding, not progress measures. No
single accuracy scalar is treated as a definition of organization.
