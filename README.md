# causal-fabric

Autonomous mathematical and computational research on the structure, cost, and operational use of multipartite dependence in finite spacetime regions treated as transducers.

## Read first

- **`GOAL_SPEC.md`**, **`ASSUMPTIONS.md`**, **`COUNTEREXAMPLES.md`** — Cadence-lean-style goal interrogation, assumption census, and counterexample ledgers (protocol adapted from `~/cadence-lean/spec-interrogation/TEMPLATE.md`).
- **`report_round15.md`** — latest Round-15 synthesis: endogenous homeostatic regulation and the first thermostat in cellular spacetime — algebraic vs dynamical vs organizational closure, Rule-54 resource-recruiting oscillator baseline refutation, declared 4-state radius-3 endogenous thermostat construct, limited minimality/requisite-variety criteria, sustained `T=100000` certificate, Lean `Round15` core, adversarial replication and source-audited novelty.
- **`report_round14.md`** — Round-14 synthesis: automatic discovery and exact certification of self-maintaining organizations in cellular spacetime — algebraic vs dynamical vs organizational closure, bounded rule-only discovery and panel classification, perturbation/damage-repair/resource-recruitment experiments, reproduction with heritable variation, sustained organization long-horizon protocols, closure-based cybernetic criteria, Lean `Round14` core, adversarial replication and source-audited novelty.
- **`report_round12.md`** — Round-12 synthesis: iterated particle-ontology closure (species canonicalization/IDs and Round-11 reconciliation, bounded Rule-110 iterations 8→15→30 species with domain-cap escape, 13-rule panel classification), sustained long-horizon (Rule-54 p=8 domain-phase interface ring with 4 elastic collisions per 250-step recurrence block, `X_{t+250}=shift_238 X_t`, event-driven prediction to `T=100000`; plus preserved obstructions for the earlier Rule-110 table and Rule-54 8-species ether constructions), microscopic conservation bridges (Rule-184 exact particle-number bridge; Rule-54/110 obstructions; Sausedo-Solorio audit), closure-based cybernetic criteria, bounded hierarchy evidence, Lean `Round12` core, adversarial replication and source audit.
- **`report_round13.md`** — Round-13 synthesis: reference-free theory of emergent structure in cellular spacetime — vacuum-phase domains, particles as morphisms, the Rule-110 phase-interface reference-bias witness and 210-entry reclassification, reference-free multi-vacuum discovery and compressed admissible-configuration graphs, iterated closure/chemistry and general theorems, topological phase-displacement charge and microscopic bridges, intrinsic identifiability/composition limits, domain-aware event-driven simulator with sustained `T=10^5` certificates, adversarial replication and source audit.
- **`report_round11.md`** — Round-11 synthesis: automatic derivation of effective particle physics from classical CA rules — rule-derived vacuum/background discovery, persistent-object certificates, Rule-110 species catalogue and exact collision tables, table-relative conserved laws, event-driven simulator with reproduction theorem, decisive long-horizon Rule-110 prediction (`T=100,000`), intrinsic-boundary/identifiability limits, adversarial replication and source audit.
- **`report_round10.md`** — Round-10 synthesis: QCA/CA-spacetime bridge model, discrete causal order/no-signaling and rational-boost lattice obstruction, continuum Lorentz/Poincaré recovery with explicit remainder bounds and finite-range obstructions, Dirac/Weyl/3+1D Dirac QCA constructions, fermion doubling, finite Hilbert/Born semantics, GF(2)/stabilizer-Clifford bridge, area-law/operator-entanglement bounds, relativistic wavepacket obstructions, independent replication and source novelty audit.
- **`report_round9.md`** — Round-9 synthesis: additive finite-horizon boundary-transducer renormalization-group rank/composition theorem, constructive object discovery (Rules 184, 54, 110), scale/frame/geometry/natural-boundary results, adversarial replication and source novelty audit.
- **`report_round8.md`** — Round-8 selected frontier theorem: conditional parity-hardness/lower bound for arbitrary-SLP additive Rules 60/90/102, with independent adversarial and source-novelty audits and synthesis.
- **`report_round7.md`** — Round-7/7B clock-free interface theory, compressed spacetime prediction, nonlinear structural classes, hardness boundaries, and synthesis.
- **`report_round6.md`** — Round-6 frontier theorems and counterexamples.
- **`report_round5.md`** — Round-5/5B account: amortized shared-program economics, temporally correlated boundary processes, hierarchical/grammar-compressed spacetime computation, compact predictors, port partitions, approximation, unknown environments, lower bounds, causal/stochastic, library caching, grammar inference and incompressibility.
- **`report_round4.md`** — Round-4 collapse theorem, partial-observation/closed-cover and CA witness, constrained tensor rank, composition/feedback invariance, h≥2 response scans, and full-accounting benchmark.
- **`report_round3.md`** — Round-3 account of contextual computational complexity \(C(R\mid E)\), collapse results, CA context atlas, operational benchmark, and required closing summary.
- **`report.md`** — Round 1–2 calibration, tensor geometry, frames, transducers, composition, and causal baselines.
- **`ROUND3_BRIEF.md`** and **`LANE_BOARD_ROUND3.md`** — Round-3 program and lane ownership.
- **`sources.md`** — source-audited theorem ledger and preprint/formalization caveats; full entries in `sources/`.
- **`claims.tsv`** — integrated claim ledger (3065 rows; 213 from Round 15, 223 from Round 14, 173 from Round 12, 232 from Round 13; labels: proved, independently reproduced, numerically supported, conjectural, refuted).
- **`BRIEF.md`** and **`context.md`** — full research brief and canonical conventions.

## Quick reproduction

```bash
bash tools/reproduce.sh --quick
# equivalently (parallel test runner):
python3 seed.py
python3 tools/run_tests_parallel.py
(cd proofs/lean && lake build)
python3 tools/verify_manifests.py
```

`--quick` runs the supplied calibration seed, the full integrated test suite (2361 tests at the Round-15 checkpoint) with file-level parallelism (`tools/run_tests_parallel.py`; Lean checker files run sequentially in one group to avoid `lake` races; override concurrency with `REPRO_JOBS`), the Lean build including the `Round8`–`Round15` targets (57 jobs), and SHA-256 checks of committed data manifests (89 Round-15 hashes, 105 Round-14 hashes, 100 Round-12 hashes, 118 Round-13 hashes, 112 Round-11 hashes, 116 Round-10 hashes, 142 Round-9 hashes and all prior manifests). On the Round-15 checkpoint the quick suite completes in ~60 s with `REPRO_JOBS=16`.

## Full reproduction

```bash
bash tools/reproduce.sh --full
```

This regenerates all experiment outputs/manifests, reruns the ring atlas, frame tables, causal benchmarks, source-linked claim merge, tests, Lean build, and manifest verification. Lane commands run in dependency-ordered parallel waves (round producers before their adversarial/aggregator lanes; calibration prefix stays sequential; `REPRO_JOBS` bounds concurrency). See `experiments/*/notes.md` for lane-specific commands and evidence labels.

## Layout

- `seed.py` — supplied calibration fixture (untouched).
- `experiments/reference/` — independent exact interpreter, sparse tensor engine, shared fixtures.
- `experiments/matroids/` — packed GF(2), matroid flattening identity, tripartite stabilizer counts, ordinary-time Rule 90 characterization.
- `experiments/geometry/` — Euclidean/tripod price algebra, restrictions, rank bounds, nonlinear projection search.
- `experiments/ring_atlas/` — finite ring atlas, all-256 small-ring enumeration, linear scaling, staged matched pairs (data + manifest).
- `experiments/transducer/` — open-rectangle gluing, causal quotient/memory benchmark, light-cone and environment checks.
- `experiments/observability/` — grouped sensors, active probing, feedback forcing.
- `experiments/composition/` — gluing witnesses, exact/distributional coarse-graining.
- `experiments/adversarial/` — independent replication and Round-2 witness/port-bundling checks.
- `experiments/frames/` — frame/wiring ablation and nonfactorized-gap search.
- `experiments/round9_*` — Round-9 boundary-transducer CRG lanes (`renorm_model`, `renorm_compose`, `renorm_additive`, `renorm_nonlinear`, `renorm_frame`, `renorm_horizon`, `renorm_bench`, `renorm_geometry`, `renorm_natural_boundaries`, `renorm_selfsimilar`, `renorm_spec_adv`, `renorm_adv`, `coord_horizon`), object-discovery lanes (`object_theory`, `object_rule110`, `object_rule184`, `object_rule54`, `object_intervention`, `object_adv`) with manifests and exact certificates.
- `experiments/round10_*` — Round-10 QCA/quantum/relativity lanes (`qca_model`, `qca_nosignal`, `sr_discrete_boost`, `sr_continuum_limit`, `qca_dirac`, `qca_doubling`, `qm_hilbert_born`, `qm_stabilizer_clifford`, `qca_entanglement_geometry`, `relativistic_objects`, `qca_bench`, `sr_adv`, `qm_adv`, `spec_adv`) with manifests and exact certificates.
- `experiments/round12_*` — Round-12 iterated-closure lanes (`closure_model`, `rule110_closure`, `panel_closure`, `bench`, `sustained`, `conserved_bridge`, `cybernetic`, `hierarchy`, `adv`, `spec_adv`) with manifests and exact certificates.
- `experiments/round15_*` — Round-15 endogenous-homeostasis lanes (`homeo_formalism`, `rule54_thermostat`, `panel_homeostasis`, `minimal_conditions`, `bench`, `competitive_thermostat`, `regulatory_mechanisms`, `sustained_homeostasis`, `cybernetic`, `adv`, `spec_adv`) with manifests and exact certificates; Lean `proofs/lean/Round15.lean`.
- `experiments/round14_*` — Round-14 self-maintaining-organization lanes (`org_formalism`, `org_discovery`, `panel_org`, `bench`, `perturbation`, `reproduction`, `sustained_org`, `cybernetic`, `competitive_org`, `competitive_hunt`, `adv`, `spec_adv`) with manifests and exact certificates; Lean `proofs/lean/Round14.lean`.
- `experiments/round13_*` — Round-13 reference-free domain/morphism/closure/identifiability lanes (`refdom_formalism`, `refdom_discovery`, `closure_chemistry`, `closure_theory`, `topo_charges`, `intrinsic_id`, `bench`, `domain_sim`, `cybernetics`, `unified`, `adv`, `spec_adv`) with manifests and exact certificates.
- `experiments/round11_*` — Round-11 automatic-particle-physics lanes (`vacuum_discovery`, `object_discovery`, `rule110_catalog`, `collisions`, `intrinsic_boundaries`, `bench`, `conserved`, `simulator`, `rule110_long`, `adv`, `sim_intrinsic_adv`, `spec_adv`) with manifests and exact certificates.
- `proofs/lean/` — Lean 4 algebraic certificates (no Mathlib), including `Round9.lean` (30 theorems), `Round10.lean` (35 theorems: light-cone support, causal preorder, rational boosts/lattice obstruction, GF(2)/symplectic, rational unitary inner product, diagonal POVM Born normalization, Gaussian phase unitarity, local-unitary marginal invariance) `Round11.lean` (35 theorems: support cones, background phase formula, Rule-170/184 conservation, 4-species charge conservation, simulator/observation commutation, translation equivariance) and `Round13.lean` (35 theorems: phase-domain/interface invariants, cyclic charge telescoping, morphism charge additivity/gauge, monotone Boolean fixed point/growth obstruction, rewrite conservation, ECA table agreement, segment non-identifiability).
- `tests/` — integrated exact/numerical tests and Round-2 cross-checks.
- `tools/` — claim-ledger merger, manifest verifier, reproduction driver, parallel pytest runner (`run_tests_parallel.py`); Round-8 certificate: `experiments/round8_additive_bounds/proof_certificate.json`.
- `sources/` — structured source audit files and lane-4 claim ledger.
- `data/`, `reports/`, `notes/` — auxiliary data/working notes.

## Central findings (short)

- **Round 13 frontier (reference-free emergent structure):** vacuum-phase/domain segmentation with particles as morphisms `A--p-->B` and charge `Q(p)=phi_right−phi_left mod p`; exact Rule-110 ring-1120 `[281,302)` shifted-6 witness (409+ correlated defect counts 11…291; interfaces −1/2 and 2/3; charges 6+8=0 mod 14) and reclassification of all 210 Round-11 unresolved entries; reference-free multi-vacuum discovery with compressed admissible-configuration graph costs; iterated closure/chemistry (3 rounds 13→11→1 new species; 1757-experiment reaction network; 21-species autocatalytic core; panel classes vacuous/ballistic/weak/partial/open) and general finite-closure/hierarchy/obstruction theorems; topological charge theorem + microscopic Rule-184 bridge (Rule-54 torsion; Rule-110 bridge open); intrinsic identifiability/composition negatives; domain-aware event-driven simulator with reproduction theorem and sustained `T=10^5` certificates (seven-domain ring `X_{t+4}=shift_{-2} X_t`, collision onset t=905 interval (932,946), 112M cell-steps vs interface ops); adversarial `closure-adv` (317 checks 0 failures) and `spec-adv` (295 checks 0 violations); source audit `partially_novel` at most (52 entries).
- **Round 11 frontier (automatic particle physics from classical CA rules):** rule-only background discovery + localization-certified object discovery + Rule-110 species catalogue (12 species) + exact collision tables (544 R110 / 10 R54 / 2 R184 entries) + table-relative rational conserved charges with microscopic checks/refutations + event-driven simulator with reproduction theorem `H1`–`H6` + decisive Rule-110 long-horizon prediction (`T=100,000` on 2240-cell ether ring, 3 certified annihilation events, 501/501 direct rows, recurrent-tail induction certificate, 3 events/171 patches vs 224M hypothetical cell-steps) + intrinsic-boundary/identifiability limits; independently replicated (`rule110-adv`, `sim-intrinsic-adv`, `spec-adv`); source audit `partially_novel` at most.
- **Round 10 frontier (QCA / quantum / special relativity):** explicit finite-dimensional unitary QCA model + Round 1-9 bridge dictionary; proved finite light-cone/causal-order/no-signaling theorems and rational null-coordinate boost group law with integral lattice Lorentz obstruction; explicit-remainder scaling recovery `omega^2=c^2p^2+m^2c^4+O(a^4)` (`C6=761580037/8847360`), `|v_g|<=c`, leading Poincaré algebra, and exact finite-range obstructions to exact Lorentz invariance; explicit 1+1D Dirac, 2+1D Weyl and 3+1D Dirac QCA constructions (minimal 4D coin) with doubling analysis; exact finite Hilbert/Born semantics (axioms vs derived; dim-2 non-uniqueness), GF(2)/stabilizer-Clifford bridge, area-law/operator-entanglement bounds; independent replication `sr-adv`/`qm-adv`/`spec-adv`; source audit `partially_novel` at most. No completed theory of nature claimed.
- **Round 9 frontier (additive boundary-transducer CRG):** proved all-scale rank theorem `r(w,T)=min(w,(a+c)T+2)` for all 16 affine GF(2) radius-one ECA block transducers (open port, current-edge output, all rows); `2^r` quotient classes; submultiplicativity and strict compose→minimize compression iff `beta=(a+c)T+2<w1+w2`; dyadic regime classification H1–H4 with cost units separated; Frobenius self-similarity H5 weak proved / strong partial/open. Independently replicated (`renorm-adv`, `renorm-spec-adv`); source audit `partially_novel` at most.
- **Round 9 object discovery:** constructive bounded discovery of persistent moving objects with exact moving-region boundary-transducer certificates and sensors/actuators/memory/environment for Rule 184 (`10` particle, q=3), Rule 54 (ether glider, q=4), Rule 110 (ether p=14,s=10; glider velocity 2/3, minimal window 7, temporal period 3, displacement 2); adversarial alternative boundaries/speeds/frames and negative controls; independent replication `object-adv`/`object-intervention`.
- **Round 8 selected frontier (target A):** fixed additive binary radius-one Rules 60/90/102 on arbitrary SLP-compressed rows with binary `T` are parity-P-hard under `P != parity-P` (certificate `R8-A-RULE60-90-102-OPHARD`); canonical-dyadic SLPs remain polynomial and Rule 150/105 remain open.
- Rules 90 and 102 at \(t=1\) have identical grouped party-cut spectra but exact tensor ranks 4 versus 7; Rule 170 is locally equivalent to the \(2\times2\) matrix-multiplication tensor.
- At \(t=2^k\), party cuts remain flat of log-rank \(2t\) and output entropy is \(2t\), but Rule 90 and Rule 102 differ by an output block shift \(S^t\). Free output translations/reflections collapse the gap; charging nearest-neighbor wiring makes it model-dependent.
- The \(N=9,t=3\) connected dihedral-robust witness has exact gap \(\log_2(16/7)=1.192645\) bits, but arbitrary port rebundling collapses/reverses it and local invertible equivalence decomposes it into bounded \(t=1\) factors. No extensive irreducible gap was found.
- Euclidean price is a negative control on EPR/GHZ normal forms; tripod \(8/3\) and the OpenAI \(\omega=9/4\) lower bound are unverified preprint/contact claims and remain conditional.
- Operational experiments give exact causal quotients and measured sensor/control gains from grouping/feedback, but no proved bridge from tensor geometry/\(g\) to a causal or predictive advantage.

## Evidence discipline

Estimates are never silently promoted to certificates. Modular ranks are lower bounds; numerical eigenvalues are tolerance-checked support only; exact rational/integer values and Lean theorems are explicitly scoped. External literature facts vs locally proved facts vs unverified preprints are separated in `sources.md` and `claims.tsv`.
