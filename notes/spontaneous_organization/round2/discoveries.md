# Round 2 Discoveries — what changed, what was refuted, what remains open

*Round-2 discoveries record, 2027-01-01. Governing vision: [`DIRECTION.md`](../../../DIRECTION.md).*
*Labels match the notes: `[theorem]`, `[finite exact]`, `[counterexample]`, `[boundary]`, `[negative]`, `[numeric diagnostic]`, `[open]`. These are Round-2 working inferences across the existing lane records, not new theorems or experiments. No physical/quantum/gravity/agency/selection claim is made.*

## 1. What is genuinely new or clarifying in Round 2 (with scope and caveats)

1. **Finite extinction is an obstruction theorem with a sharp rank/decay boundary.**
   - `[theorem]` A1: finite uniform-enabled absorption with explicit block bound `P_s(T>kL)<=(1-M^-L)^k`, `P(T<∞)=1`, `E_s[T]<=L M^L`, and Lane-C exact `rank R(s) = dist(s,zero)` with `D=n+mL`, `M=n+2m`, `q=1/4` (K4), `1/3` (C4/P4).
   - `[theorem]` A2: finite dichotomy `q_E=1` iff every reachable bottom SCC meets closed `E` iff `E` accessible from every reachable state; support-graph-only qualitative classification; exact survival/recurrent-organization/eventual-persistence formulas; no unconditional zero-one law.
   - `[counterexample]` Countable biased random walk shows finiteness essential (`P_i(hit0)=(1/2)^i<1`); non-closed targets, mixed bottom classes, terminal deadlocks outside `E`, recurrent-but-not-persistent organization are exact boundaries.
   - **Caveat:** the general finite absorbing-chain theorem is standard (Norris/Grinstead–Snell); Round-2 novelty is the explicit event-model packaging, rank identity, exact finite worlds and boundaries. Full Lane-C asymptotics open.

2. **Lifetime class is measure-, initial-condition- and conditioning-dependent, not a single scalar.**
   - `[theorem]`/`[finite exact]` A4: `D_n` has rate-weighted mean `H_n` but UES event count `n`; `R_n(ρ)` bounded critical/exponential at `ρ<1/=1/>1`; `C_n(c)` critical `~1/2 ln n` from one seed vs `~1.5687 sqrt(π/2) sqrt(n)` from macroscopic occupancy; `c>1` exponential rate `ln c-1+1/c`; basal `B_n(m)` `Theta(n^m)`; exact finite Lane-C register means; CE1–CE7.
   - `[boundary]` Finite exponential mean is metastability, never `P(τ=∞)>0`; QSD/spectral `1/λ_1` differs from single-seed mean; `[numeric diagnostic]` only.
   - **Caveat:** asymptotic constants are prior art (Doering et al. 2005; Ball et al. 2016; Mountford et al. 2016); full Lane-C scaling open; A3 absent.

3. **Four geometry layers are operationally distinct, and several claimed geometric necessities fail.**
   - `[finite exact]` B3: supplied potential vs realized active vs effective causal vs observer-recoverable geometry diverge in exact worlds (supplied hop 1 vs active hop 2; same active link with effective 1 vs ∞; joint hyperedge `{0,1}`; direct/relay trace-equivalent relation size 4 with d_eff 1 vs 2 and cost 2 vs 3; dead-link/no-link trace-equivalent reading all sites relation size 2; restricted/frozen schedule and hop/cost changes; permutation equivariance).
   - `[theorem]` B2 T1–T2/T5/T6 and Prop 3.1/3.2/4: one-site/read-radius causal-cone/latency bounds; horizon coverage; enabling redundancy and blocked-damage Menger separators; renewal inequality; sequential throughput exactly 1 write/event for every graph; bounded-degree low diameter forces Moore ball growth.
   - `[finite exact]`/`[boundary]` B2 seven-world `n=8` table: under writable damage min unrecoverable damage = 3 (three SCAFFOLD sites) and every recoverable set costs `|D|` in all seven worlds (diam 1–7, κ 1–7); geometry idle when a surviving seed regrows. Star8 vs Wagner_M8 (same diam 2, separators 1 vs 3); cube vs Wagner (both 3-regular, κ=3, diam 3 vs 2); complete8 vs path8 identical writable minima.
   - **Caveat:** endogenous/costed/self-maintained geometry (B1/B4) missing; supplied adjacency in B2/B3; no dimension/curvature/physical claim.

4. **Blinded homogeneous discovery is a negative primary result, with exact null/measurement boundaries.**
   - `[negative]` C4 primary H1 failed at L=2: constant-negative tree for DYN (23 positives/193 negatives; accuracy 0.893519 = majority; balanced 0.500; TP 0, FN 23); L=3 balanced 0.857626 (18 TP/13 FP/5 FN) but accuracy margin +0.023 < preregistered +0.10. H2/H4 not supported; H3 (nulls) and H5 (sensitivity) supported.
   - `[finite exact]` C1 H360: 360 rules/90 held-out; 576/576 worlds and 33,408/33,408 fields exact; K6 iid 284/360 active-heterogeneous, 76 frozen, spatial order 0; C6 iid active pos/neg/zero 112/98/53; no active homogeneous sink, no decay/repair/role/cumulative organization. `[counterexample]` scalar proxies refuted (identity TV=0 frozen; random_reset active/heterogeneous TV=0 spatial order 0).
   - `[finite exact]` C2: 132/132 queries, 1,716/1,716 fields, 13/13 leakage checks, 8/8 verification, 17 unittest; public descriptors conflict (2/2/4 groups); definition/horizon/coarse-graining/initial-condition flips; null rates show persistent organization is common in random symmetric rules (e.g. K3 G36 heterogeneous&active 19/36).
   - `[calibration]` C3: exact G36/null counts, support-skeleton counts, multiple-testing resolution floors (`1/n!`, `1/(B+1)`, `B>=719` for M=36, α=1/20), FWER inflation.
   - **Caveat:** single-agent procedural blinding, supplied topology, finite n≤8; C4 is a negative result, not evidence of absence beyond its class; C2 exactness is definitional/pipeline validation.

5. **Operational necessity is world-level, dual, and relative; guarded self-maintenance has an exact obstruction.**
   - `[finite exact]` D1: 11,664-state rootless `n=4,L=2` world; saturated bridge removals 144/2,094 kill closed reachability; vacancy bridge removals 30/2,094 lose same-support maintenance but extend in 3; renewal 2→1 kills maintenance 144/1,134; 1,080/1,920 non-bridge removals preserve; 34/716 self-maintaining acyclic states despite cycle correlation `φ=0.588`; all 1,808 single-node ablations restorable in 1; whole-support removal unrecoverable; all 716 closed become self-maintaining if decay allowed as repair; extension loss not independent of maintenance loss (0/348).
   - `[theorem]` D2: no guarded singleton regenerative core (12,416 cases); guarded finite single-site-damage no nonempty D-closed `Attr(K)` (3,632 cases; 17,320 unguarded controls). `[counterexample]` nonunique/empty-intersection minimal cores; bootstrap M, refresh-only C, static identity, unguarded setter, toggle noise incidental; state/rule/predicate cuts differ.
   - `[theorem]` D3: `C_k` ESD=k vs `F_k` ESD=1 with identical counts and one-event repair; single-guard MGR `ESD` = guard-digraph condensation height, `ESD<=|A|-1`; `T_k` logarithmic in sites. `[counterexample]` serial counter, OR-guard union height 3 vs ESD 1, bundling LAD unbounded vs ESD 1, naive inclusion height, inert padding, external-repair collapse, `C_∞` unbounded depth/no uniform finite repair budget.
   - `[theorem]` D4: `V_min` = minimal transversals of `M`; `∩M` = individually necessary roles; `[counterexample]` X1 predicate-encoded/passenger/budget flip, X2 redundant pair, X3 Dittrich–Speroni 6/8 organizations including ∅/singletons, X4 interface bisimulation, X5 trace-identical opposite ablation; fake-core F1–F9; invariance I1–I4; obligations DO1–DO9.
   - **Caveat:** N2 world/ablation/disturbance-relative; N3 class-level necessity and TM-40 open; D4 note-only; D1/D2/D3 finite deterministic single-damage with supplied nucleation/core; no stochastic/fair-schedule analogue.

6. **Causal-history soundness and scheduler attribution are repaired and bounded.**
   - `[theorem]` E2: corrected operational independence (non-vacuity, no enabling/disabling, commutation) and trace soundness; causal histories ≠ linearizations; `P_E/P_W/P_T` differ; KL/`d2` budget curve and Doob `h`-transform; deterministic plan sandwich. `[counterexample]` attribution is baseline/prior/cut/ablation/policy-class relative (damaged +1 bit, undamaged -0.322 bits, plan 0; trace costs 0.415/0.585/1 bits).
   - `[theorem]` E3: additive resource accounting commutes with the causal quotient; serialisation collapses classes and priority traps on `disrupt_0`; resource-restricted selection-information sandwich. `[finite exact]` path6/cycle6 calibration: path L5 all four laws goal prob 1/8 yet TV(UE,UH)=7/20, TV(UE,UC)=7/16; cycle L6 UE=US=11/32, UH=53/156, UC=19/56; local budget 1 vacuous disruption-free but raises full-action goal probability; equal total budget 5 unequal viability; C1–C9.
   - `[counterexample]` E4: equality is policy-class relative (A8 unrestricted 0.1926 bits vs time-homogeneous 3 / time-indexed 1 bit); arbitrary-baseline `q_min` needs support/positive infimum; `P_T` trace-level lift underdetermines history-level `c_0,N_eff` (uniform-within-trace T1(k): `N_eff=k!`, `c_0=k+log2(k!)`; class-atomic `N_eff=1,c_0=k`); Gouda closure not necessary; measure-zero fair D8 invisible to KL vs positive-measure D9 visible; Round-1 B scoping corrections.
   - **Caveat:** E1 missing; infinite-horizon/per-step KL, measure-zero fairness, state-memory gaps, self-paid endogenous budgets open; E3 calibration supplied path6/cycle6.

7. **Contact-process/FACM reference and exact finite model; no asymptotic FACM theorem.**
   - `[calibration]` F1 primary-source reference map and explicit non-transfer boundaries: finite graphs die a.s. (Mountford et al. p. 2; re-fetched); Z^d Harris threshold/critical extinction; bounded-degree tree exponential lifetime (Theorems 1.1–1.3 p. 3; re-fetched); star Eyring–Kramers; two tree thresholds; DK DP/CDP; dynamic edges immunise or lower threshold; adaptive network first-order/negative feedback.
   - `[theorem]` (ODE-only) F2 mean-field: invasion `λ=1` independent of pair parameters; saddle-node `λ_SN<1`, tricritical `κ=1-δ`, jump; main example `λ_SN≈0.617564`, jump `≈0.683772`. `[finite exact]` exact N=6..16 rational times; micro-lumping N=4,5; neutral control `δ_D=δ_A` equals fixed CP; `[numeric diagnostic]` flagged slopes 0.0873/0.2280/0.5225.
   - `[calibration]` F3 note-only persistence-notion ledger: nonvanishing finite-time, recurrence, positive recurrence, `P(τ=∞)>0`, `Eτ=∞`, a.s. survival, and growing-finite-graph non-attainment of `P(τ=∞)>0`.
   - **Caveat:** F4 missing; no rigorous FACM infinite-volume/local-lattice threshold/exponent; F2 ODE is a candidate limit; maintenance cost not charged; matching degree≤1; finite FACM absorbs a.s.

8. **Exact information lower bounds and tensor-blindness pairs; no scalar predictor.**
   - `[theorem]` G1: persistence capacity = `cc(G_k(E))` (known single-site `G_1`, unknown overwrite `G_2`, k-site `G_k`); box separation by coordinate-support disjointness; `[finite exact]` L1 non-monotone by capacity, representation operations (conditioning raises capacity while lowering L1), correlation premium `R` (3R vs 4R; n=4 budget frontier), causal-complexity `n_min(R)=1+ceil(log2 R)` known and small unknown `{2:3,3:5,4:5,8:6,16:7}`, alphabet-sum frontier (ternary advantage at R=9).
   - `[counterexample]` G3: R4 vs P4 identical all 7 cut ranks=2 and MPS `(2,2,2)` but survival 15/16 vs 5/16; C1 vs C2 same size/cut ranks/MPS/L1/TC but survival 3/8 vs 1/2. `[theorem]` lossless box distance 1; `d≥2` forces L1≥1; matching L1=m^2-m, TC=log2 m; Singleton-type `|C|<=q^{n-t}` with n=4 maxima 16,8,2,2,1. `[theorem]` repair-event complexity repetition 1 vs parity 2 (bound n-2) despite equal bond dimension.
   - **Caveat:** G2/G4 missing; finite support/damage/erasure only; no single examined scalar orders persistence; premium encoding-class relative; tensor/MPS is linear algebra not physical geometry.

9. **Two exact alternative foundations, not yet compared.**
   - `[theorem]`/`[finite exact]` H1 OCS: global-section obstruction characterization, tree triviality, cycle H^1; 3,375 → 405/165/240; min obstruction support 6; one-probe indistinguishability; cover relativity; mixed 27-node sector; extension monotonicity; crystal/noise counterexamples.
   - `[theorem]`/`[finite exact]` H2 CSM: n≥3 minimality for drive; exact D values (currents `7/55`,`1/2`; `sigma`; committor `9/10`); seven counterexamples C1–C7; fixed-law self-enabling obstruction Prop 2.
   - **Caveat:** finite supplied cover/law, no formation/generativity, no shared-benchmark comparison; H1 Segura (2026) full text inaccessible; H2 dimensionless log-ratio not physical entropy.

## 2. Refuted, failed or bounded ideas (retained as results)

- **C4 primary H1 refuted** (L=2 constant-negative tree; balanced 0.500; L=3 misses accuracy gate); H2/H4 not supported.
- **Single-scalar organization proxies refuted** across C1, C2, D1, D2, G1, G3, H1, H2.
- **Writable-damage geometry necessity claims bounded:** graph diameter/connectivity/boundary idle in exact n=8 minima across seven worlds.
- **Low-diameter / high-degree / cut-capacity unqualified claims refuted:** star8 vs Wagner_M8; complete8 vs path8; sequential throughput 1 write/event; cut capacity only under declared concurrency.
- **Naive minimality/core claims refuted:** guarded singleton impossible; D-closure obstruction; nonunique/empty-intersection cores; bootstrap/refresh/static/unguarded/noise incidental cores; token vs rule vs predicate cuts differ.
- **Naive depth claims refuted:** nested-SM inclusion height, layered ablation bundling, OR-guard union height, serial repair length, count identities all fail.
- **Scheduler/measure unqualified claims refuted/bounded:** equality over unrestricted history-dependent policies only; baseline/prior/cut relative; trace lift underdetermines history-level quantities; Gouda closure not necessary; measure-zero fair failure invisible to KL; Round-1 `T1(k)` `P_T` row corrected.
- **Tensor/correlation unqualified claims refuted:** identical complete flattening ranks/MPS/total correlation/projection loss with different erasure persistence; no single examined scalar orders persistence; causal event complexity differs from tensor bond dimension.
- **Alternative-foundation degenerate cases:** OCS crystal `C00` (unique global mode, no nontrivial extension), noise `FFF` (maximal robustness by vacuity), one-probe indistinguishability; CSM occupancy without current (`S_crystal2`), positive EPR without differentiated organization (`N`), reference/measure-dependent selection, quench extinction, role-dependent lifetime, stationary snapshot not orienting current.

## 3. Missing or failed lanes (not discoveries)

- **Absent subprograms:** A3, B1, B4, E1, F4, G2, G4. No result is inferred for them.
- **Round-2 Lean is partial (concurrent):** `experiments/spontaneous_organization/round2/lean/Round2Central.lean` (sha256 `780e1b78...`, 08:37) compiles rc0 in synthesis with 12 standard-axiom `#print axioms` checks, covering the generic finite uniform-enabled extinction obstruction and a 2-state witness/boundary. A1 `LEAN_READY_STATEMENTS.md` (Lane-C rank/instantiation/model obligations) remains uncompiled; D3/D4/E3/F2/G1/G3/H1/H2 have no Lean formalization. The file is a concurrent worker's artifact; earlier 08:33 revision failed per `VERIFICATION_ROUND2.md`.
- **Protocol incompleteness:** full shared-protocol lane artifact set only for C1/C4 (C2 partial; E3 manifest); no unified Round-2 gate/benchmark; no gate totals invented.
- **No autonomous rootless cumulative organization with endogenous costed geometry demonstrated** in any Round-2 lane; all positive self-maintenance/depth results use supplied seeds/nucleation/cores or external drives.

## 4. What would count as a next conceptual advance

1. A costed endogenous-maintenance world with self-generated links and matched fixed-vs-adaptive comparison, showing either a genuine long-lived benefit or an exact no-benefit bound (answers B1/B4).
2. A class-level necessity theorem or counterexample for self-necessitation (N3/TM-40) under a declared realization class, with the invariance quartet satisfied (answers D4).
3. A rigorous infinite/growing FACM threshold or scaling theorem, or an exact counterexample showing mean-field bistability does not survive stochastic fluctuations (answers F4).
4. Complete scheduling-information/resource theory with measure-zero fairness and self-paid endogenous budgets, and a characterization of minimal memory for optimal policies (answers E1).
5. A shared-benchmark cross-formalism comparison of OCS/CSM against operational lanes and each other, with non-tautological generative/maintenance verdicts.
6. Independent-team blinded replication on richer rule classes/topologies and generated connectivity, with strong nulls and preregistered balanced-accuracy gates.

*No physical, quantum, gravitational, curvature, dimension, agency, evolutionary-selection or universe-resemblance discovery is claimed.*
