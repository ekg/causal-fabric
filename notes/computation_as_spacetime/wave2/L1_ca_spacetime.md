# L1 — Anonymous CA Spacetime Fabrics (Wave 2)

*Orientation.* This lane addresses the DIRECTION.md question of what computational/causal structure requires of a fabric, specifically the Wave-2 laboratory mandate: build complete finite CA spacetimes with coordinates, timestamps, cell identities, schedules and rule labels stripped, then test what is reconstructible and what is not. Competing explanations kept distinct: (i) causal-template geometry alone, (ii) causal order plus event-state coloring, (iii) syntactic rule dependency, (iv) perturbation-realized effective dependence, (v) reversible dynamics where time orientation is a gauge. A conceptual advance here is an exact separation of recoverable intrinsic structure from supplied representation plus explicit non-identifiability witnesses; failure would be reporting only numerical proxies (counts/hashes) without checking exact maps or actual dependence. Assumptions: finite periodic spacetime, synchronous CA specialization, causal template = local update scope, state bit retained as event color. Unresolved: infinite/asymptotic fabrics, background sweeps, 2D grid-coordinate reconstruction, and any physical lift.

## Methods (all stdlib Python; `run_experiment.py`, ~7 s)

- **Fabrics** (`fabrics/*.json`): events only `{"id", "state"}`, edges only `[cause, effect]`; serialization scan confirms no x/y/t/coord/time/cell/rule keys. Ground truth is kept only in `results.json` metadata.
- **Rules**: Rule 90 (61×41 events), Rule 110 (61×41), Conway Life B3/S23 on 16×16 torus (T=12, 3328 events), reversible block CNOT `(a,b)->(a,a⊕b)` with alternating pairings (40×25, 1000 events), plus a causal-only 1D radius-4 template (81×11, in-degree 9) as a control. Dense seeded random initial conditions.
- **Relations**: causal-template transitive closure; syntactic dependency = rule-table support and its transitive closure; effective dependence = (a) one-step do-intervention on realized local context, (b) full forward perturbation from each source (all sources for 1D/block, 128 sampled sources for Life). Effective relations are checked for transitivity violations.
- **Reconstruction from anonymous fabric**: longest-path rank (graded check), shared-predecessor overlap graphs (1D cycle reconstruction; Life king graph), shell-growth dimension estimator with linear-cone bracket, and local determinism in both edge orientations using structurally recovered neighbor positions/center.

## Exact results

- **Rank/local structure**: every main fabric is graded with uniform level widths (61, 61, 256, 40). Shared-predecessor overlap reconstructs a single cycle for Rule 90, Rule 110 and the radius-4 1D template; Life yields a degree-8 graph on 256 nodes (overlap histogram {1:512, 2:1024, 3:512, 4:512, 6:512}).
- **Dimension**: shell-growth exponent = 1.0 (Rule 90), 1.0 (Rule 110), 2.0 (Life, all local exponents exactly 2.0), 1.0843 (radius-4 1D template), 1.1162 (block CNOT). Same in-degree 9 in radius-4 1D and Life but different dimension.
- **Temporal direction**: forward/reverse state ambiguity rates: Rule 90 0 / 0.955, Rule 110 0 / 0.707, Life 0 / 0.902. In the reversible block CNOT CA the reversed trajectory reproduces the forward layers exactly (`gate_involution = true`), while anonymous local-template determinism fails both ways (0.75/0.75) because pair-swap is a template automorphism. Causal-only 1D cylinder edges are invariant under reversal composed with `(t,x)->(T-t,x)`.
- **Syntactic vs effective**: Rule 90 support `[left, center, right] = [T,F,T]`; direct effective fractions **1.0, 0.0, 1.0**; 313,418 effective pairs vs 750,300 syntactic and 1,423,740 template reachable pairs; exact match to the mod-2 binomial sum over torus images (**0 mismatches over all event pairs**); transitivity violation 0.6325. Rule 110 support all three; direct effective fractions **[0.339, 0.742, 0.804]**; 410,233 effective pairs = 0.288 of 1,423,740 syntactic/template pairs; transitivity violation 0.4847. Life support all 9; neighbor direct fractions ≈0.381–0.391, center **0.228**; 42,824 sampled effective pairs = 0.212 of sampled reach; transitivity violation 0.526. Block CNOT direct support exact (first output pair-first only; second both); 64,920 effective pairs = 0.315 of template; transitivity violation 0.496.
- **Labelled vs anonymous invariants**: Rule 90 and Rule 110 share the identical template edge set (7320 edges), comparability count 1,423,740 and causal-only 1-WL hash `7126216d8e371f0e`; state coloring separates them (`eb630f807a2a3413` vs `4ff26a8b8e413c7c`, complement-gauge canonical). Life `093294bea3f3efcc`, block CNOT `bd0037a6f378b0bb`. 1-WL is only a cheap invariant; explicit maps provide the proofs.

## Explicit non-identifiability witnesses

1. **Rule-free causal graph**: identical template graph for Rule 90 and Rule 110; dynamics is wholly in the state coloring.
2. **Complement gauge 90↔165**: exact isomorphism of all 2501 events/edges with state complement; both state-colored WL hashes coincide modulo complement (`eb630f807a2a3413`).
3. **Mirror gauge 110↔124**: reflection `(t,x)->(t,-x)` gives an exact event/edge isomorphism between Rule 110 and Rule 124 (mirror rule, 124(l,c,r)=110(r,c,l)).
4. **In-degree 9 ambiguity**: 1D radius-4 template vs 2D Life, same local in-degree, dimensions 1.084 vs 2.0.
5. **Bounded causal access**: Rule 90 tori of widths 101 and 61 with the same initial patch on [-12,12] have identical depth-6 state-labeled causal diamonds (49 events). Global circumference is not locally identifiable.
6. **No causal-order arrow**: edge-reversed cylinder is isomorphic to forward; irreversible rules get an arrow only from states; reversible block CA admits exact reversed trajectory under the same rule.

## Limits

Finite periodic fabrics only (n=61, T=40; 16×16, T=12; 40×25; 81×10). Single dense random background except the bounded-access control; Rule 110 ether/background sweep not run. Life perturbation and transitivity sampled (128 sources); 1D ECA and block perturbations exhaustive. Shell-growth dimension has finite-H bias (radius-4 1.084, block 1.116). 2D grid coordinates not reconstructed (only king graph). 1-WL incomplete; explicit mappings are the evidence. Rule 110 universality not re-proved (cited). No relativity/quantum-gravity claim.

## References actually checked

- Cook, M. (2004), *Universality in Elementary Cellular Automata*, Complex Systems 15(1):1–40, DOI 10.25088/ComplexSystems.15.1.1. PDF pp. 1–12 read: p. 1 Rule 110 F table and universality claim; Sec. 3 gliders. https://content.wolfram.com/sites/13/2023/02/15-1-1.pdf
- Surya, S. (2019), *The causal set approach to quantum gravity*, Living Reviews in Relativity 22:5, arXiv:1903.11544v2. Abstract, Sec. 1–2 and Sec. 4.1 read: Theorem 2.1 (HKMM conformal isometry); Eq. (14) ordering fraction r=2R/(n(n-1)); Eqs. (17)–(18) Myrheim–Meyer estimator; midpoint scaling (Bombelli 1987; Reid 2003). https://arxiv.org/html/1903.11544v2
- Bombelli, Henson & Sorkin (2009), *Discreteness without symmetry breaking: a theorem*, Mod. Phys. Lett. A24:2579–2587, arXiv:gr-qc/0605006 (abstract checked: no equivariant local direction map from Poisson sprinklings; obstruction to finite-valency Lorentz-invariant graphs). https://arxiv.org/abs/gr-qc/0605006
- Rupe & Crutchfield (2018), *Local causal states and discrete coherent structures*, Chaos 28, 075304, arXiv:1801.00515 (abstract checked: behavior-driven local causal-state reconstruction on ECA). https://arxiv.org/abs/1801.00515

Full data: `experiments/computation_as_spacetime/wave2/L1_ca_spacetime/results.json`; methods/README in same directory.
