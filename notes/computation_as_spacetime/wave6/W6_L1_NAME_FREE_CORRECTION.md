# W6 — L1 Name-Free Correction (Wave 6)

*Correction note for the Wave-2 computational laboratory lane L1 at
`experiments/computation_as_spacetime/wave2/L1_ca_spacetime/`.*

## Orientation (required)

1. **Conceptual question from `DIRECTION.md`.** `DIRECTION.md` asks what
   computational/causal structure requires of a fabric, and separates observable
   behavior and interventions, causal realization, and geometric or other
   mathematical representation. L1 studies what is recoverable from anonymous
   event/state/edge fabrics (complete finite CA spacetimes with coordinates,
   timestamps, cell identities, schedules and rule labels stripped). The
   correction ensures that the reconstruction procedure really is driven by the
   anonymous fabric alone, rather than leaking known generator identity into the
   choice of algorithm or parameters.
2. **Alternatives and assumptions held open.** The lane keeps distinct: causal
   template geometry alone; causal order plus event-state coloring; syntactic
   rule dependency; perturbation-realized effective dependence; reversible
   dynamics where arrow is a gauge. The structural detector (ring-preferred,
   then block, then generic) is one deterministic modeling convention among
   possible structural conventions; it is not claimed canonical. Finite periodic
   synchronous CA specialization and dense seeded initial backgrounds remain
   explicit assumptions. No physical, quantum-gravity, curvature, agency or
   novelty claim is made.
3. **What counts as an advance, boundary result, or failure.** The correction's
   advance is methodological: reconstruction dispatch, overlap threshold,
   sample rank and dimension horizon are now computed from fabric structure and
   recorded with inspectable rationale, and are invariant to fabric-file and
   outer-key renaming. Failure would be a name-conditioned reconstruction
   pretending to recover structure from anonymity; that is what was removed.
   The negative/non-identifiability findings of L1 are preserved unchanged.
4. **Avoiding proxy progress.** This is a correction, not progress by counts of
   theorems, probes, hashes or tests. The load-bearing evidence is the old/new
   selection rule, the explicit numerical deltas from removing name conditioning,
   the invariance test, and the fact that all exact non-identifiability witnesses
   and headline dependence numbers are unchanged. The five finite fabrics are
   not treated as a general classifier benchmark.
5. **Unresolved questions and redirection.** Infinite/asymptotic fabrics,
   background sweeps, 2D grid-coordinate reconstruction, and a completeness or
   uniqueness theorem for structural dispatch remain open. The correction does
   not redirect the central question; it removes an implementation confound that
   could have overstated what the anonymous fabric recovers.

## Old rule (auditor-flagged name conditioning)

In the previous `run_experiment.py` (~lines 902–909, main per-fabric loop), the
known generator key `name` selected the reconstruction algorithm and all
parameters:

```python
if name in ("rule90", "rule110"):
    det = determinism_1d_structured(N, edges, states, ri, min_overlap=2)
elif name == "life":
    det = determinism_life_structured(N, edges, states, ri)
else:
    det = determinism_forward_reverse(N, edges, states)
dim = dimension_estimate(reach, ri, max_h=8 if name != "life" else 6)
overlap = overlap_analysis(
    N, edges, ri,
    sample_rank=2 if name != "life" else 1,
    threshold=4 if name == "life" else (8 if name == "radius4_1d_template" else 2),
)
```

This leaked generator identity into computational selection: which determinism
routine ran, the overlap sample rank and threshold, and the dimension horizon
`max_h`. In particular the radius-4 ring template was forced to generic tuple
determinism, and Life's H budget was a hardcoded 6.

## New rule (name-free structural procedure)

`analyze_fabric(fab)` accepts only the anonymous fabric object (event ids, state
bits, directed edges) and reads no filename, key or generator label.

1. **Rank and threshold-free overlap profile.** Compute longest-path rank and
   gradedness. Select the sample rank structurally as the first non-minimal rank
   with nonempty level (rank 1 for all five fabrics; for uniform graded fabrics
   the overlap profile is identical at every interior rank). At that rank,
   compute the full pairwise shared-predecessor overlap multiplicity histogram
   (including zero-overlap pair count) and, for every observed positive overlap
   value `t`, the graph summary: edge count, degree histogram, regularity,
   regular degree, connected-component sizes, closed-neighbourhood size (if
   regular), and whether the graph is a single connected 2-regular cycle (>2
   nodes).
2. **Bulk in-degree.** Derive `bulk_in_degree` as the mode of in-neighbour counts
   over non-minimal ranks.
3. **Deterministic structural detector (priority recorded in rationale).**
   - **`ring_cycle`**: choose the largest observed threshold `t` whose overlap
     graph is a single connected 2-regular cycle (>2 nodes). Dispatch
     `determinism_ring_structured` with ordered in/out-neighbour cycle windows of
     size `bulk_in_degree` (generalized from triples to odd contiguous windows;
     the contiguous arc is checked explicitly on the reconstructed cycle).
   - **`block_2d`** (only if no ring cycle): consider observed thresholds where
     the overlap graph is regular with degree `bulk_in_degree - 1` (closed
     neighbourhood size equals the block size) and every rank-2 in-neighbourhood
     has a unique maximizer of summed pairwise predecessor-block overlap. Choose
     the largest such threshold and dispatch `determinism_block_structured` with
     `block_size = bulk_in_degree`.
   - **`generic_local`** (otherwise): plain ordered in/out-neighbour tuple
     determinism (`determinism_forward_reverse`). The reported profile threshold
     is the largest observed positive overlap for inspection only; it selects no
     specialized routine.
4. **Dimension horizon.** `dimension_estimate` takes the fixed budget
   `max_h = 8`, sets `H_requested = min(8, height)`, and reduces `H` while the
   shell at `H` fills the whole rank level (`shell >= max level width`), so a
   finite-size saturation tail is not read as local cone growth. Output records
   `H_requested`, `H`, `level_width`, `saturation_cap_applied`.
5. **Inspectability.** Per fabric, `results.json →
   fabrics.<key>.common_predecessor_overlap` records the overlap histogram,
   every threshold graph profile, detector, dispatch name, derived threshold,
   sample rank, bulk in-degree, block-centre check and `rationale` strings.
   Definitions and `checks.name_free_structural_dispatch` summarize the rule.

**No remaining name-based branch in anonymous computation.** Generator labels in
`results.json` keys, ground-truth builders, effective-dependence sections,
supplied-coordinate labelled invariants and report strings remain labels by
design. The selection path (`analyze_fabric`, `overlap_and_dispatch`,
`dimension_estimate`, determinism routines) contains no generator-name literal
and no `if`/ternary condition on a variable named `name`; this is checked
statically and dynamically by `tests/test_name_free.py`.

### Structural outcomes (all derived from each fabric's anonymous graph)

| fabric key (report label) | detector | derived threshold | sample rank | bulk in-degree | H | evidence |
|---|---|---|---|---|---|---|
| `rule90` | `ring_cycle` | 2 | 1 | 3 | 8 | cycle on 61 nodes; hist `{1:61,2:61}` |
| `rule110` | `ring_cycle` | 2 | 1 | 3 | 8 | cycle on 61 nodes; hist `{1:61,2:61}` |
| `life` | `block_2d` | 4 | 1 | 9 | 7 | degree-8 king graph; 256/256 unique rank-2 centres, min score gap 7 |
| `block_cnot` | `generic_local` | 2 (profile only) | 1 | 2 | 8 | 20 disjoint pair edges; 0/40 unique centres, fallback |
| `radius4_1d_template` | `ring_cycle` | 8 | 1 | 9 | 8 | cycle on 81 nodes; hist `{1:81,…,8:81}` |

## Changed numbers and digests

**Fabrics unchanged.** Removing name conditioning does not alter anonymization;
all five `fabrics/*.json` SHA-256 hashes are byte-identical to committed values:

- `block_cnot.json` `bd1afa004857072ebb610b027aa2b97ee9a1a0bc632f46e07ec6b3461926dac6`
- `life.json` `2e5ba74a4eec38c7b28a1d87f08296a4dc69781974a7d39584faeab2f07abf23`
- `radius4_1d_template.json` `df8f0cca840c7f11d6275044071580289cf1fd62c14ae501f256e049abfd09af`
- `rule110.json` `2a82e56fe54dbbb3c512ea56351ff143746a364c8212d6014bfe6a3fa3780074`
- `rule90.json` `475025009863390cb2d9f3ff40b987109224a3c14d29b37d0e2ae111c00a31cb`

**Digests.**

- L1 stable canonical core digest (excluding volatile `runtime_seconds` and
  `generated_utc`): old `4a2af503f3ff6e5e8a639386b3ec4689c565e5a0a3088b66a6d52c0568d4a38d`
  → new `6fd41594237fbf55bdcb9ef6df87deb180feeb3266fae2b623e5178312aef1cd`.
  `verify_all.py` was updated to the new expected digest.
- `results.json` full-file SHA-256 (includes volatile fields): old
  `1de1d72fa97bfc6faf99e9fc5866401a9e30086ad2569361620aeb07518c4875` →
  new `f0a21cfa5139be0030e085863e85c31e0d945ca2c84b3c8115002a395507537e`
  (after the recorded full-verifier run).
- `verify_all.py` SHA-256 after edit:
  `5466842635623337b6b4c5753a3fa2ea93d7cad0fafb336deaf915ec28f7cb33`.
- `verification_summary.json` SHA-256 after full run:
  `f29630bbacbadd9606ed2d2cc1577290bbb73a60568bbc4c4c8de72d29ef554d`.

**Numerical changes from removing name conditioning.**

1. **Life dimension horizon:** `H` 6 → 7 (`H_requested` 8,
   `saturation_cap_applied = true`, `level_width = 256`). `shell_counts` adds
   `225.0`: `[9,25,49,81,121,169]` → `[9,25,49,81,121,169,225]`;
   `local_exponents_h_to_h1` becomes six entries, all `2.0` (was five, all
   `2.0`). `dimension_estimate` stays **2.0** and `dimension_estimate_last`
   stays **2.0**. The embedded `non_identifiability.local_degree_9_ambiguity.life_dimension_estimate`
   reflects the same metadata update; the ambiguity conclusion is unchanged
   (Life 2.0 vs radius-4 1.0843).
2. **Radius-4 determinism dispatch:** previously generic tuple determinism
   (forward/reverse `contexts_observed = 1`, `repeated_contexts = 1`,
   `ambiguity_rate_repeated = 0.0`, no method field). Now structural
   `ring_cycle` window determinism of size 9: forward `contexts_observed = 9`,
   `repeated_contexts = 9`, `skipped_events = 81`; reverse
   `contexts_observed = 10`, `repeated_contexts = 10`, `skipped_events = 0`;
   `ambiguity_rate_repeated = 0.0` and `functional_on_observed_support = true`
   in both directions; method `"cycle-reconstructed ordered in/out-neighbour
   windows (size 9)"`. The temporal-direction interpretation is unchanged
   (`both directions functional (no local determinism arrow)`).
3. **Recorded sample rank:** `2` → `1` for `rule90`, `rule110`, `block_cnot`,
   `radius4_1d_template` (Life already 1). The overlap histograms and chosen
   graph degree histograms at rank 1 are identical to those previously computed
   at rank 2 on these uniform graded fabrics.
4. **Added inspectable fields/delimiters:** structural dispatch block
   (threshold graph profiles, `zero_overlap_pairs`, block-centre check,
   rationale), dimension metadata (`H_requested`, `level_width`,
   `saturation_cap_applied`), `definitions` correction to describe the actual
   shell-growth estimator and structural dispatch, `checks.name_free_structural_dispatch`,
   and four verifier checks plus the L1 pytest-style suite.
5. **Unchanged:** all headline and negative results. Effective pairs
   `313418 / 410233 / 42824 / 64920`, all WL hashes and order invariants, all
   dimension estimates (`1.0, 1.0, 2.0, 1.1162, 1.0843`), all six explicit
   non-identifiability witnesses, parameters and external-reference records are
   unchanged.

## Evidence and commands

Run from the repository root (or the lane directory with adjusted paths):

```bash
python3 experiments/computation_as_spacetime/wave2/L1_ca_spacetime/run_experiment.py
# exit 0, ~7.2 s; rewrote results.json; fabrics hashes unchanged

python3 experiments/computation_as_spacetime/wave2/L1_ca_spacetime/tests/test_name_free.py
# exit 0; {"ok": true, "tests": 3}

python3 -m pytest -q -p no:cacheprovider \
  experiments/computation_as_spacetime/wave2/L1_ca_spacetime/tests/test_name_free.py
# 3 passed

python3 experiments/computation_as_spacetime/wave2/verify_all.py
# PASS: 168/168 checks, 15/15 commands, 17.993s;
# wrote verification_summary.json; overall_ok true
```

`tests/test_name_free.py` demonstrates:

- no generator-name literals in the thirteen anonymous selection/reconstruction
  functions and no `if`/ternary condition on variable `name` anywhere in
  `run_experiment.py`;
- per-fabric `analyze_fabric` entries are equal to stored `results.json`
  entries and invariant under fabric-file renaming, top-level JSON key-order
  shuffling, and arbitrary renaming/rekeying of the outer result dictionary;
- serialized per-fabric analysis entries contain no generator label text;
- structural detector classes, derived thresholds, sample ranks, H budgets and
  the radius-4 window contexts are as recorded above.

No new external literature claims or citations were introduced. The four
primary references already recorded in L1 (Cook 2004; Surya 2019; Bombelli,
Henson & Sorkin 2009; Rupe & Crutchfield 2018) are untouched; no web search or
primary-source re-fetch was required for this internal selection correction,
and no novelty is claimed.

## Limits

- **Finite examples only:** the structural detector and its priority are
  exercised on five finite fabrics, not proved complete or unique for arbitrary
  local causal fabrics. The priority order ring → block → generic, the
  threshold derivation rules, sample-rank choice and fixed H budget are a
  modeling choice; alternative conventions could classify ambiguous cases
  differently. All rationales are stored so the convention is inspectable.
- The ring ordered-window key requires an odd contiguous window (all present
  rings have bulk in-degree 3 or 9); an even-arity ring would need an extension
  or another dispatch convention.
- Finite-H shell-growth bias remains (radius-4 1.0843, block CNOT 1.1162);
  saturation capping only prevents reading a full-level shell as cone growth.
- Ground-truth generation, labelled coordinate invariants, effective-dependence
  sections and report keys still use generator labels by design; only anonymous
  reconstruction selection was made name-free.
- Downstream Wave-4 `R9_explorer` embeds a frozen earlier L1 snapshot/hash
  (`1de1d72…`); it was not regenerated here because it is outside the assigned
  Wave-2 correction scope and remains a historical snapshot.
- No infinite/asymptotic, physical, quantum-gravity, curvature or novelty claim
  is made.

## Files touched

- `experiments/computation_as_spacetime/wave2/L1_ca_spacetime/run_experiment.py`
- `experiments/computation_as_spacetime/wave2/L1_ca_spacetime/tests/test_name_free.py` (new)
- `experiments/computation_as_spacetime/wave2/L1_ca_spacetime/results.json`
- `experiments/computation_as_spacetime/wave2/L1_ca_spacetime/README.md`
- `experiments/computation_as_spacetime/wave2/verify_all.py`
- `experiments/computation_as_spacetime/wave2/verification_summary.json` (regenerated by full verifier)
- `experiments/computation_as_spacetime/wave2/README.md`
- `notes/computation_as_spacetime/wave2/L1_ca_spacetime.md`
- `notes/computation_as_spacetime/wave6/W6_L1_NAME_FREE_CORRECTION.md` (this note)

No commit was made. Unrelated pre-existing working-tree modifications were not
touched.
