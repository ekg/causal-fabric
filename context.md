# Canonical research context

## Core object

Treat a finite region of spacetime as a transducer: forget its interior and retain the exact relation among boundary ports. Keep three questions distinct:

- **Structure**: which dependencies are present, and which transformations preserve them?
- **Cost**: under specified free operations, what resource must any realization consume? Give allowed constructions and lower bounds.
- **Use**: does the invariant guide a concrete decision such as partitioning a simulator, retaining state, or placing a sensor? Compare with a strong inexpensive baseline.

Central bet: multipartite dependence can matter even when every cut looks identical. Strongest objection: the distinction may come entirely from port bundling. Investigate both. A precise impossibility/collapse result is success.

## Calibration conventions

- Complex amplitudes for tensors; Boolean dynamics over GF(2).
- On the ring of three cells, party A/B/C groups `(x_i, y_i)` with local dimension 4.
- Static free operations for the calibration comparison: arbitrary invertible local linear transformations on parties. This is not a causal model and need not respect time.
- Rule convention: `f_r(l,c,h) = (r >> (4*l + 2*c + h)) & 1`. Rule 90: `y_i = x_{i-1} XOR x_{i+1}`. Rule 102: `y_i = x_i XOR x_{i+1}`. Rule 170: `y_i = x_{i+1}`.
- The three-site graph tensor is unnormalized: `T_F = sum_x |x_0,y_0>_A |x_1,y_1>_B |x_2,y_2>_C`, `y = F(x)`.
- Normalize graph tensors by `2^(-N/2)` only when computing entropies.
- For scaled tests, `t = 2^k`, `N = 3t`, evolve `t` steps, partition into three contiguous blocks of `t` cells paired input-output at the same coordinates.
- Always state whether exact integer rational, modular, or numerical SVD evidence is being reported. Modular ranks give lower bounds on rational rank; numerical SVD needs tolerance sweeps and is not a certificate by default.

## Allowed-operation separation

Never conflate:
1. static tensor conversion under local invertible maps (or restrictions), where output translation may be zero cost;
2. physical/nearest-neighbor causal realization, where wiring/translation has an explicit cost;
3. observer access separately to past and future;
4. classical probability/entropy profiles and tensor amplitudes.

A price inequality obstructs conversions; it is not automatically a protocol or physical energy.

## Required evidence and labels

Label claims: proved, independently reproduced, numerically supported, conjectural, refuted. Preserve negative results and contradictions. Do not present the tuned calibration as generic complexity, a new matrix multiplication algorithm, or a CA runtime bound. Parameterize results by omega where relevant; keep exact, border, and asymptotic rank separate. Do not assign a price to an arbitrary nonlinear tensor from a picture of its wires.

## First open target

An extensive gap that survives optimization over output translations and reflections and has no decomposition into repeated bounded-size triples in the original dependency graph. First give output translations zero cost and recompute, then charge them with a concrete nearest-neighbor wiring/causal model. Compare fixed laboratory frame, best moving frame, and worst frame, and give an operational task making a choice appropriate.

## Round-1 lanes and ownership

1. reference implementation and shared fixtures (`experiments/reference/`)
2. matroids and stabilizer normal forms (`experiments/matroids/`)
3. tensor geometry and bounds (`experiments/geometry/`)
4. source and theorem audit (`sources/`)
5. nonlinear dynamics and finite ring atlas (`experiments/ring_atlas/`)
6. open spacetime transducer and causal quotient (`experiments/transducer/`)
7. observing and controlling (`experiments/observability/`)
8. replacement under composition (`experiments/composition/`)
9. independent adversarial replication (`experiments/adversarial/`)
10. frame/wiring ablation and operational interpretation (`experiments/frames/`)

Each lane edits only its own directory (and, for lane 4, the source files it owns). Write lane-local `claims.tsv` and `notes.md`. Commit your work in your worktree and report branch, commit, tests, changed files, and open risks so the coordinator can integrate.

## Operational baselines that must not be replaced by a decorative metric

- Exact minimal contiguous MPO bond dimensions for a fixed open-chain ordering are flattening ranks; a new invariant cannot beat that optimum for the same task.
- Exact causal-state quotient with free clock/layer transitions: worst-case persistent bit cost is `ceil(log2(max class count))`; compare retaining all w bits, linear observability rank, ordinary time-cut rank, and query caching; count transition storage and runtime separately.
- For Alice/Bob one-message apex prediction, exact message count is the number of distinct truth-table rows. Prove any bridge before applying a tensor bound to a causal protocol.
- For linear sensors/actuators, compare individual spacetime observations with grouped traces charged once; solve small grouped instances exactly before greedy.

## Reporting and stopping rules

Maintain `README.md`, `sources.md`, `claims.tsv`, `experiments/`, `proofs/`, `tests/`, `data/`, `report.md`. Include quick/full reproduction, machine-readable parameters, hashes, resource logs, and a checker per central certificate. After two rounds without progress on a branch, record the obstruction and redirect. Never rank rules by a vague scalar called complexity. A single counterexample can settle a universal claim; a fit to small sizes cannot establish an exponent. If a metric is algebraically determined by a baseline, stop benchmarking it as an independent predictor.
