# Round 9 brief — emergent computational structure and the computational renormalization group

Goal `mxyix18n-ylh23w`: develop a rigorous, experimentally grounded theory of emergent computational structure in cellular-automaton spacetime. The central object is the **boundary transducer of a finite spacetime region** and its transformation under spatial/temporal composition, minimization, coarse-graining, and changes of reference frame. A second required pillar is **constructive discovery of persistent computational objects / natural subsystem boundaries** from microscopic CA dynamics alone (sensors, actuators, memory, environment, and alternative-boundary comparison).

Round 8's compressed additive hardness is supporting mathematics, not the center of this round. Preserve all Round 1–8 results, negative results, cost accounting rules, and exact-arithmetic discipline.

## Core model (to be refined, not assumed proved)

For a fixed finite deterministic radius-one Boolean CA \(F_R\) on a declared boundary (ring / open absorbing block / infinite zero-padded line), take a rectangular spacetime region \(R=[a,b]\times[0,T)\). Its **boundary transducer** exposes declared incoming boundary streams and outgoing boundary streams at the left/right/temporal interfaces. The interior row/configuration is the hidden state; transition/output are induced by the local rule and boundary conditions. Declare whether initial states are all interior rows, a fixed background, or a specified initial-set. The **minimal causal realization** of the region is the behavioral quotient (Myhill–Nerode / Mealy equivalence) of this deterministic transducer with respect to the declared external interface. Cost is reported as a tuple, never collapsed silently:
- persistent state bits and minimal state count;
- transition/output table entries or program bits;
- interface/port bits per step;
- encoder/clock/phase bits if an explicit clock is supplied;
- field, boundary, fixed-vs-input rule, \(N/T\) encoding (where compressed), and uniformity.

Spatial composition glues adjacent block interfaces (including feedback); temporal composition cascades time slabs; **renormalization** merges blocks into larger blocks and minimizes at each scale. A frame change is a declared spacetime transform (Galilean shift \(x\mapsto x-vt\), time blocking \(\tau\), spatial block size \(b\), observation/coarse-graining map). The iteration `compose -> minimize` at increasing scale is the **computational renormalization group** (CRG).

## Hypotheses to test (distinct cost measures; do not conflate)

| Label | Possible CRG behavior | Interpretation |
|---|---|---|
| H1 | normalized minimal state/cost converges to a constant | macroscopic dynamics simplify under minimization |
| H2 | state grows logarithmically in scale/width | long-range but compressible dependence |
| H3 | state grows proportionally to boundary size | information transport dominates |
| H4 | minimal realization complexity grows rapidly (e.g. exponential/full state) | internal computation resists elimination |
| H5 | effective dynamics/summary recurs across scales | computational self-similarity / universality classes |

A theorem must identify the exact rule class, boundary, initial-set, block/time coarse-graining, cost measure and hypothesis. A counterexample must give a finite exact witness and the claim it refutes. Bounded scans are supporting evidence, never proof of asymptotic behavior.

## Object / cybernetic discovery problem

A **computational object** is a moving or persistent spacetime region \(R_t=[a+vt,b+vt]\times[t,t+\tau)\) whose internal state gives an exceptionally economical causal explanation of its future boundary behavior relative to the microscopic row and to neighboring regions. From the minimal boundary transducer (and controlled boundary interventions where defined), distinguish:
- **sensors**: incoming ports/channels whose variation changes future boundary outputs;
- **actuators**: outgoing ports/channels whose behavior is controlled by internal state;
- **memory**: residual state classes needed beyond immediate input/output;
- **environmental dependencies**: external channels/background/boundary sites that the object's persistence relies on.

Natural subsystem boundaries are cuts/partitions that minimize a declared combined boundary-transducer/interface cost or stabilize under repeated minimization. Algorithms must derive candidate objects/boundaries from microscopic dynamics, give an exact worked example, and adversarially compare plausible alternative regions/speeds/frames. Do not infer agency from low description length alone; distinguish functional/interface claims from metaphor.

## Required standards

- Every theorem/algorithm states exact model, interface, initial-set, allowed replacement class, encoding, cost unit and boundary.
- Use exact integer/rational/GF arithmetic; deterministic seeds; bounded searches; no arbitrary brute force.
- Labels: `proved`, `independently reproduced`, `numerically supported`, `conjectural`, `refuted`. Preserve negative/collapse results.
- Each lane owns only its declared directory/test file; commit in its isolated worktree with `notes.md`, `claims.tsv`, `manifest.json`, `data/results.json`, tests; report branch, commit, commands, exact counts, verdict, open risks.
- Independent adversarial replication and primary-source novelty audit are mandatory before final synthesis.
- Up to 20 concurrent swarm agents; redirect or stop a lane after two rounds without progress.

## Wave 1 priorities

1. Exact model, behavioral quotient, cost tuple, composition and coarse-graining definitions.
2. Composition/minimization algebra theorems and finite witnesses.
3. Additive/linear CRG scaling theory + exact finite certificates.
4. Nonlinear CRG experiments and bounded scaling scans.
5. Frame/coarse-graining transformations and effective geometry.
6. Object-discovery definitions, Rule-110 glider discovery, Rule-184/other particle discovery.
7. Primary-source novelty audit (CA renormalization/coarse-graining, causal emergence, glider/agent detection, minimal transducers).
8. Lean formalization of decisive core lemmas.
9. Benchmark/certificate package and adversary-ready manifests.

## Deliverable milestones

- `renorm-model`: exact model + hypotheses table + checks.
- `renorm-dynamics`: complete theorem/certificate or explicit counterexample about CRG composition/minimization behavior across scales.
- `object-discovery`: constructive algorithm + exact persistent-object/boundary example + sensor/actuator/memory/environment analysis + adversarial comparison.
- `scale-geometry`: exact results/counterexamples on coarse-graining, frames, natural boundaries and scale universality.
- `adversarial-novelty`: independent replication + primary-source novelty ledger.
- `verification-synthesis`: integrated claims, tests/Lean, manifests, report, quick reproduction, clean pushed repository.
