# L1 — Anonymous Spacetime Event Fabrics from Finite Cellular Automata

Wave-2 computational laboratory lane L1. Self-contained, Python 3 standard library only.

## Files

- `run_experiment.py` — builds the ground-truth CAs, anonymizes them into fabrics, computes all invariants and counterexample checks, writes `results.json`.
- `tests/test_name_free.py` — stdlib/pytest checker: no generator-name literals or `name`-conditioned dispatch in the selection path; per-fabric analysis is invariant to fabric-file renaming, top-level JSON key-order shuffling and outer result-key renaming; structural detector classes/derived parameters are recorded.
- `results.json` — full results, definitions, parameter record, explicit isomorphism checks, and references checked.
- `fabrics/*.json` — anonymized output fabrics. Each event has only `{"id": int, "state": bit}`; each edge is `[cause_id, effect_id]` (causal-template cover relation). No cell coordinates, timestamps, cell identities, update schedules or rule labels appear anywhere in these files (verified by serialization scan; see `checks.anonymization` in `results.json`).
- `README.md` — this file.

Run: `python3 run_experiment.py` (≈7 s, no dependencies) and `python3 tests/test_name_free.py`. No external repository files are modified and no commit is made.

## Model and definitions

Finite complete spacetime fabrics = every cell-time event in a finite periodic spacetime, treated as a DAG whose directed edges are the **causal template**: the local update scope that generates the light-cone order.

| fabric | rule | size | template in/out-degree (bulk) |
|---|---|---|---|
| `rule90` | ECA Rule 90 (`left XOR right`) | 61 × 41 = 2501 events | 3 |
| `rule110` | ECA Rule 110 (Cook 2004, p. 1 table) | 61 × 41 = 2501 events | 3 |
| `life` | Conway Life B3/S23, 16×16 torus | 3328 events, T=12 | 9 (3×3) |
| `block_cnot` | reversible 1D block CA, per pair `(a,b)->(a,a XOR b)`, alternating pairings | 40 × 25 = 1000 events | 2 |
| `radius4_1d_template` | causal-only 1D radius-4 template (no dynamics) | 81 × 11 = 891 events | 9 |

Initial configurations are dense pseudo-random (seeded; recorded in `parameters`).

Three distinct dependence relations are computed:

1. **Causal template order**: transitive closure of the fabric edges.
2. **Syntactic dependency**: rule-table support (an input slot is syntactically used iff flipping it in some rule-table context changes the output); syntactic reach is the transitive closure of support edges.
3. **Effective dependence**: (a) *realized direct*: flip one input slot of a realized event and evaluate the immediate target (do-intervention); (b) *multi-step perturbation*: flip a source event, evolve forward, and record every later event whose state changes. Effective dependence is background-dependent and need not be transitive.

Other definitions (rank, dimension estimator, temporal-direction test) are recorded verbatim in `results.json → definitions`.

## Reconstruction from the anonymous fabric only

All reconstruction uses only anonymous ids, state bits and directed edges. The structural dispatch, derived parameters and rationale are stored per fabric in `results.json → fabrics.<key>.common_predecessor_overlap`; no generator name, supplied coordinate, pre-set threshold or name-selected `max_h` enters the selection path.

- **Rank**: longest directed path from minimal events; graded iff equal to shortest-path rank. All main fabrics are graded, with uniform level widths (61 for 1D ECA, 256 for Life, 40 for block CNOT), recovering temporal extent and slice cardinality up to time reflection.
- **Threshold-free overlap profile and structural dispatch**: at the first non-minimal rank, compute the full pairwise shared-predecessor overlap multiplicity histogram and the graph profile (degree histogram, regularity, components, single-cycle test) at every observed positive overlap threshold. Priority dispatch, recorded with rationale: (1) **ring-cycle** if some observed threshold makes the overlap graph a single connected 2-regular cycle (>2 nodes); use ordered-cycle-window determinism with window size = bulk in-degree; (2) **2D block** otherwise if some threshold gives a regular overlap graph whose closed neighbourhood size equals the bulk in-degree and every rank-2 in-neighbourhood has a unique predecessor-overlap centre; use block-centre determinism; (3) **generic local** otherwise; use plain ordered in/out-neighbour tuple determinism. Derived thresholds: 2 (Rule 90, Rule 110), 8 (radius-4 template), 4 (Life), 2 (block CNOT, profile only; generic fallback). All five derive sample rank 1 (the first interior rank); uniform graded fabrics have the same overlap histogram at every interior rank. Rule 90, Rule 110 and radius-4 reconstruct a single cycle (`reconstructed_cycle = true`) with degree 2; Life yields the degree-8 king graph at derived threshold 4 on 256 nodes (`block_center_check` confirms 256/256 unique centres, minimum score gap 7); block CNOT has 20 disjoint pair-overlap edges and fails the unique-centre condition, so it falls back to generic determinism. The concrete overlap histograms and rationale are in `results.json → fabrics.*.common_predecessor_overlap`.
- **Dimension**: shell-growth estimator from minimal-rank events. Let S(h) be the mean number of reachable events at exact rank difference h; local exponents `d_h = log(S(h+1)/S(h)) / log((2h+3)/(2h+1))` are exact for 1D (`2h+1`) and 2D (`(2h+1)^2`) lattice cones. The H budget is fixed at `min(8, height)` and reduced before a shell fills the entire rank level (finite-size saturation is not local cone growth). Results: Rule 90 **1.0**, Rule 110 **1.0**, Life **2.0** (H=7 after saturation cap; all six local exponents exactly 2.0), radius-4 template **1.0843** (last 1.0493), block CNOT **1.1162**.
- **Temporal direction**: compare whether event state is a function of structurally reconstructed in-neighborhood vs out-neighborhood (contexts grouped per rank; Life center recovered by predecessor-block overlap; ring neighbor order and window size recovered from the cycle and bulk in-degree). Results: Rule 90 forward ambiguity 0 / reverse 0.955; Rule 110 forward 0 / reverse 0.707; Life forward 0 / reverse 0.902; radius-4 all-zero template forward/reverse ambiguity 0 (windows of size 9; contexts 9/10, both functional, no arrow). Block CNOT local-template determinism is not functional in either direction (0.75/0.75) because swapping the two cells of a pair is a template automorphism, yet the reversed state trajectory is an exact forward trajectory of the same rule (`reverse_trajectory_reproduces_forward = true`, gate involution true).

**Wave-6 name-free correction (preserved here and detailed in `notes/computation_as_spacetime/wave6/W6_L1_NAME_FREE_CORRECTION.md`).** The prior `run_experiment.py` selected determinism routine, sample rank, overlap threshold and `max_h` by the known generator key (`rule90`/`rule110`/`life`/`radius4_1d_template`). That selection is removed. Numerical changes from the name-free structural procedure: Life H **6 → 7** (shell counts add 225, local exponents six × 2.0; dimension estimate remains **2.0**); radius-4 determinism changes from generic tuple contexts (1/1) to ring-window contexts (9 forward / 10 reverse, ambiguity still 0 both ways); sample rank recorded as **1** for all fabrics (previously 2 for four fabrics; identical overlap histogram). All effective-dependence numbers, WL hashes, dimensions (1.0, 1.0, 2.0, 1.1162, 1.0843) and non-identifiability witnesses are unchanged.

## Labelled vs anonymous causal-order invariants

`results.json → order_invariants` contrasts ground-truth coordinate-labelled invariants (supplied spatial shape, dimension, T, rule identity, slice cardinality) with invariants computable from the anonymous fabric (event count, rank levels, gradedness, degree histograms, comparability count, 1-WL signatures, dimension estimate).

Key separation:

- **Causal-only invariants collide for distinct rules**: Rule 90 and Rule 110 have the identical template edge set (same n,T), the same comparability count 1,423,740, and the same causal-only 1-WL hash `7126216d8e371f0e`. Geometry of the container does not identify dynamics.
- **State coloring separates Rule 90 from Rule 110** (state-colored 1-WL `eb630f807a2a3413` vs `4ff26a8b8e413c7c`, complement-gauge canonicalized), and separates Life (`093294bea3f3efcc`) and block CNOT (`bd0037a6f378b0bb`).
- Rule 90 and Rule 165 are *not* separated by state coloring modulo complement (both `eb630f807a2a3413`), by exact construction.
- 1-WL is used as a cheap invariant only, never as a proof of non-isomorphism; all non-identifiability claims below are backed by explicit maps or exact trajectory checks.

## Syntactic vs effective dependence (headline numbers)

- **Rule 90** (n=61, T=40): syntactic support = `[left, center, right] = [True, False, True]`; syntactic cover edges 4880 (2 per target). Realized direct effective fractions = **1.0, 0.0, 1.0** (center template edge never effective). Syntactic reachable pairs 750,300; template reachable pairs 1,423,740; perturbation effective pairs **313,418**. Exact match to the mod-2 binomial (Lucas) sum over periodic images: **0 mismatches over all ordered event pairs**. Effective fraction = 0.4177 of syntactic pairs and 0.2201 of template pairs. Transitivity violations among effective triples: 10,869,102 / 17,185,652 = **0.6325** (effective influence is not transitive: paths cancel over GF(2)).
- **Rule 110**: syntactic support all three slots; realized direct effective fractions = **[0.3393, 0.7418, 0.8037]** (strong context shielding, asymmetric left/right). Syntactic reach = template reach = 1,423,740 pairs; effective pairs **410,233** = **0.2881** of them. Transitivity violations **0.4847** (12,833,343 / 26,475,266).
- **Life**: syntactic support all 9 slots; realized direct effective fractions are ≈**0.38** for the 8 neighbors and **0.2279** for the center. On 128 sampled sources (t<4, every 8th cell), effective pairs **42,824** = 0.2124 of sampled template/syntactic reachable pairs; transitivity violations **0.5259** (38,154 / 72,554). Perturbations are background-dependent; only one dense random background is tested.
- **Block CNOT**: direct support exact: first output depends on pair-first only (1.0, 0.0), second output depends on both (1.0, 1.0); multi-step effective pairs 64,920 / 206,400 = 0.3145 of template pairs; transitivity violations 0.4960.

## Explicit non-identifiability counterexamples

All verified numerically in `results.json → non_identifiability`:

1. **Rule-free causal geometry** — Rule 90 vs Rule 110 identical template edges (7320 each) and identical causal-only WL hash; dynamics lives only in the state coloring. More strongly, any ECA on the same cylinder has the same causal-template graph.
2. **Complement gauge, Rule 90 ↔ Rule 165** — Rule 165 = complement of Rule 90 output. Complementing every state in a Rule 90 fabric gives a Rule 165 fabric; explicit identity map with state complement passes for all 2501 events and edges (`states_ok`, `edges_ok`), and both state-colored WL hashes modulo complement agree (`eb630f807a2a3413`). Bit-name relabeling is a gauge, so 90 and 165 are indistinguishable without an external bit-naming convention.
3. **Mirror gauge, Rule 110 ↔ Rule 124** — `124(l,c,r)=110(r,c,l)`. Reflection `(t,x)->(t,-x)` maps the Rule 110 fabric to the Rule 124 fabric on reflected initial data; explicit isomorphism passes for all 2501 events/edges. Spatial orientation (and hence 110 vs 124) requires an external orientation gauge.
4. **Local in-degree 9 does not imply dimension 2** — radius-4 1D template and 2D Life both have in-degree 9, but shell-growth dimensions are 1.0843 and 2.0. Local arity alone is not spatial dimension.
5. **Bounded causal access cannot identify global circumference** — two Rule 90 tori of widths 101 and 61 with the same initial patch on [-12,12] have identical depth-6 state-labeled causal diamonds around a root (49 events, equal). Global topology/circumference is invisible to a bounded causal observer.
6. **No arrow from causal order alone** — the 1D cylinder template edges are invariant under edge reversal composed with `(t,x)->(T-t,x)`. Rule 90, Rule 110 and Life acquire an arrow only from the state coloring (forward functional, reverse ambiguous). The reversible block CNOT CA is bijective: reversing the trajectory with the same involution gate reproduces the forward layers exactly, so both time orientations satisfy the same global dynamics; anonymous local-template determinism is blind to the pair-role symmetry.

## Limits

- Finite periodic spacetimes only; no infinite/locally finite limit, no wrap-free asymptotic theorem.
- Random dense initial conditions; Rule 110/Life effective dependence is background-dependent and was not swept over multiple backgrounds (e.g. Rule 110 ether).
- Life multi-step perturbation is sampled (128 sources), so its transitivity fraction is a sampled estimate; 1D ECA and block CNOT perturbations are exhaustive over all sources.
- Dimension estimator is a finite-H shell-growth estimator, exact on ideal lattice cones; finite-H bias remains for radius-4 and block CNOT (1.0843, 1.1162).
- 2D spatial grid reconstruction is not attempted; Life only yields the degree-8 king graph of shared predecessors. 1D cycle reconstruction succeeds for Rule 90, Rule 110 and radius-4.
- Structural dispatch is a deterministic modeling choice on finite fabrics (priority ring → block → generic; thresholds derived from observed overlap multiplicities; sample rank = first interior rank; H capped at fixed 8 and reduced before level saturation). It is tested only on these five finite fabrics, not proved complete for arbitrary local fabrics; other valid structural detectors/dispatch conventions could classify ambiguous cases differently.
- 1-WL hashes are incomplete invariants; collision is suggestive, explicit mappings are the actual evidence.
- Rule 110 universality is not re-proved here; Cook (2004) is cited for that claim.
- No physical, quantum-gravity or relativity claim is made; this is a finite constructed laboratory.

## References actually checked

- Matthew Cook, *Universality in Elementary Cellular Automata*, Complex Systems 15(1):1–40 (2004), DOI 10.25088/ComplexSystems.15.1.1. Read PDF pp. 1–12: p. 1 defines Rule 110's 8-entry F table and states the proof of Wolfram's 1985 universality conjecture; Sec. 3 discusses gliders. URL: https://content.wolfram.com/sites/13/2023/02/15-1-1.pdf
- Sumati Surya, *The causal set approach to quantum gravity*, Living Reviews in Relativity 22:5 (2019), arXiv:1903.11544v2. Read abstract, Sec. 1–2, and queried Sec. 4.1: Theorem 2.1 (HKMM) states a chronological bijection between future-and-past-distinguishing d>2 spacetimes implies conformal isometry; Eq. (14) ordering fraction r=2R/(n(n-1)); Eqs. (17)–(18) Myrheim–Meyer estimator <R>/<n>² = Γ(d+1)Γ(d/2)/(4Γ(3d/2)) = f₀(d); midpoint scaling attributed to Bombelli (1987) and Reid (2003). URL: https://arxiv.org/html/1903.11544v2
- Luca Bombelli, Joe Henson, Rafael D. Sorkin, *Discreteness without symmetry breaking: a theorem*, Mod. Phys. Lett. A24:2579–2587 (2009), arXiv:gr-qc/0605006. Read abstract: no equivariant measurable map from Poisson sprinklings to spacetime directions (even locally); no finite-valency graph consistently with Lorentz invariance. URL: https://arxiv.org/abs/gr-qc/0605006
- James P. Rupe and James P. Crutchfield, *Local causal states and discrete coherent structures*, Chaos 28, 075304 (2018), arXiv:1801.00515. Read abstract: behavior-driven local causal-state reconstruction of coherent structures from spatiotemporal fields without analyzing equations, illustrated on ECA. URL: https://arxiv.org/abs/1801.00515
