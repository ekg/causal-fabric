# Round 16 — Tensor geometry of intrinsic computational complexity

Active goal `mxztma9n-5mt5sl`. Round 16 is a mathematics-first research round:
**extend tensor geometry itself** into a geometric theory of the intrinsic
complexity of computation, using cellular-automaton spacetime as an exact
laboratory — not as a source of finite catalogues, engineered examples,
definitional consequences or verification volume.

## Core scientific questions

1. **Geometry from multilinear dependence / asymptotic spectrum.** Given a
   tensor (or family of tensors) and its asymptotic tensor spectrum/rank
   structure, what constraints follow on the geometry, dimensionality, locality,
   depth and resource cost of networks/computations realizing it?
2. **Inverse problem.** Given boundary tensors of a spacetime region or
   network, can the effective computational geometry (dependencies, cut
   structure, causal/metric/locality geometry, minimal realization) be
   reconstructed — up to declared gauge/identifiability — or is there a no-go?
3. **New invariants and separations.** Seek genuinely new geometric
   invariants/monotones/general theorems or provable separations from existing
   rank, entropy, matroid and cut-based methods, or rigorous impossibility
   /obstruction theorems under named hypotheses. Finite CA computations are
   supporting evidence, never the central claim.
4. **Original Euclidean and arithmetic tensor geometry.** Engage deeply with the
   proofs and underlying constructions (OpenAI community papers and foundational
   asymptotic-spectrum work — see `sources.md` and `sources/round16_*`):
   Euclidean charts, normalized mean width/diagonal prices, restriction
   monotonicity, tripod/contact functional (8/3 vs Euclidean 3), arithmetic
   tensor geometry and simultaneous adelic comparison. Reconstruct proofs,
   hypotheses, gaps and where they stop for general tensors.

## Explicitly authorized understanding phase (Stage A)

The first stage is **dedicated understanding**, with no obligation to fabricate
positive new discoveries. Deliver rigorous reconstructions/expositions and an
open-problem map of the original proofs/constructions. Positive discovery work
(Stage B) follows after the understanding phase has been integrated.

## Non-negotiable standard (constraints)

- **No substitutes for mathematical discovery:** finite catalogues, engineered
  examples, definitional consequences, verification volume and bounded scans
  are not accepted as the central positive result.
- **Sustained failure is permitted and must be documented honestly:** an exact
  impossibility/no-go/obstruction theorem under named hypotheses that sharpens
  the frontier counts as a serious outcome; a failed conjecture must be recorded
  with its exact obstruction and the smallest decisive next step.
- **Exactness:** declare field/ring (R/Euclidean, Q, F_p, GF(2), number fields),
  definitions, quantifiers, hypotheses, asymptotic regime and finite caps;
  proofs or explicit certificates/provenance; bounded computation never proves
  asymptotic/unbounded statements.
- **Labels:** `proved`, `independently reproduced`, `numerically supported`,
  `conjectural`, `refuted`.
- **CA spacetime:** exact laboratory with declared rule `f_R(l,c,h)=(R>>(4l+2c+h))&1`,
  boundary/readout/gauge; no vague analogy, no physics/quantum/SR/agency/
  biological/completed-theory overclaims.
- **Preserve Rounds 1–15** reports/ledgers/negative results; source-audited
  novelty; fresh non-importing adversarial proof/counterexample audit; up to 20
  concurrent subagents/worktrees, redirect branches after two rounds without
  progress.

## Existing tensor-geometry resources in this repo (read first)

- `BRIEF.md` sections "Tensor geometry", "Matroids and information",
  "Scale it", "Experiment A/B/C/D".
- `sources.md` section "OpenAI Euclidean tensor-geometry paper", "OpenAI
  matrix-multiplication nine fourths paper and tripod", "Matrix multiplication
  rank and Alder-Strassen", "Tensor context is restriction/asymptotic rank".
- `experiments/geometry/notes.md`, `experiments/geometry/round2_notes.md`,
  `experiments/geometry/ranks.py`, `experiments/geometry/geometry_measure.py`
  (Euclidean price negative control, tripod formula, where proofs stop).
- `sources/lane4_findings.md`, `sources/lane4_sources.md`,
  `sources/round3_findings.md`, `experiments/round3_*`, `experiments/matroids/`.
- `report.md`, `report_round3.md`, `sources.md` corrections.

## Canonical conventions

- ECA rule `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`; ring cell `i` bit `i`,
  cell 0 leftmost; ring neighbours `i-1,i+1 mod N`; open blocks declared;
  background pure-shift `F_R(w)=shift_s(w)`, `L=p/gcd(p,s)` unless declared
  general temporal cycle.
- Tensors: declare leg ordering/dimensionality, field (Q/R/F_p/GF(2)), restriction
  preorder `S <= T` iff `S=(⊗ local linear maps)T`, flattening ranks, border/
  asymptotic rank vs exact rank, support functionals/spectral points, entropy/
  matroid/cut baselines; distinguish real vs complex/Hadamard transforms and
  GF(2) support from C/Q amplitudes.
- Exact arithmetic symbolic/rational/algebraic where claimed; floating point
  only as labelled supporting evidence with tolerance; deterministic code.

## Lane deliverables

Experimental lanes: deterministic exact core + `run_all.py` -> `data/results.json`,
`manifest.json` with results/source SHA-256, `notes.md` (definitions, proofs/
constructions, gaps, exact evidence, limitations, next question), `claims.tsv`
exact 9-column header (`id claim status evidence source assumptions
strongest_objection owner round`; owner `round16-<lane>`, round `16`, unprefixed
ids), `tests/test_round16_<lane>.py` passing. Source-audit lane owns
`sources/round16_*` only. Lean lane owns `proofs/lean/Round16.lean`,
`proofs/lean/round16/`, `tests/test_round16_lean.py` (do not edit lakefile.toml).

## Stage plan

- **Stage A (understanding phase, 3 concurrent + source audit):**
  A1 `tensor-foundations`, A2 `source-audit`, A3 `euclidean-chart`,
  A4 `arithmetic-geom`.
- **Stage B (discovery/experiments, 6 concurrent after Stage-A merge):**
  B1 `ca-lab`, B2 `invariants`, B3 `inverse`, B4 `separations`,
  B5 `competitive-discovery`, B6 `lean-tensor-geometry`.
- **Stage C (2 adversarial after Stage-B merge):** C1 `tensor-adv`,
  C2 `spec-adv`.
- Parent: integration, claims/manifests/reproduce waves, report_round16.md,
  G11/docs, clean pushed checkpoint.
