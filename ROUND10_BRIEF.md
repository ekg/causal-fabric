# Round 10 brief — from CA spacetime primitives to quantum theory and special relativity

Goal `mxymxm54-gtdrei`: build a rigorous foundational derivation framework from the repository's cellular-automaton (CA) spacetime primitives to finite-dimensional unitary quantum cellular automata (QCA), targeting **continuum Lorentz/Poincaré kinematics**, **Dirac/Weyl-type dynamics** and **Hilbert-space/Born-rule structure**. Every step is labelled `proved`, `independently reproduced`, `numerically supported`, `conjectural` or `refuted`; every continuum recovery or obstruction is stated under exact named hypotheses. We do **not** claim a completed theory of nature, physical constants, general relativity or experimental predictions.

## 1. Primitives available (preserve Rounds 1–9)

- **Spacetime-region boundary transducers** (Round 9 model): deterministic Mealy machine, minimal behavioral quotient, separated cost tuple (state bits, table/program/interface/clock/encoder), port/open/ring/clamped boundaries.
- **Causal cones and frames**: structural dependency cones, exact GF(2) observable cones, light-cone width `min(w, 2T+2)`, Galilean shifts, mirror, time blocking, spatial coarse-graining.
- **Additive GF(2) laws**: affine radius-one ECA `f_R(l,c,h)=(R>>(4*l+2*c+h))&1`, linear part `(a,b,c)`; exact rank `r(w,T)=min(w,(a+c)T+2)`; Frobenius `A^{2^k}=aL^{2^k}+bI+cR^{2^k}`; dyadic CRG regimes.
- **Complex-amplitude tensors / stabilizers / MPO** (Rounds 1–2): graph tensor `T_F = sum_x |x_0,y_0>...`, stabilizer normal forms (`g`, EPR/GHZ counts), exact MPO bond dimensions, Euclidean/tripod price bounds, party-cut spectra.
- **Objects/particles** (Round 9): Rule 184 `10` particle, Rule 54 glider, Rule 110 ether glider with moving-region boundary transducers and sensor/actuator/memory/environment extraction.
- **Source-audited prior landscape**: CA coarse-graining/RG, causal states, causal emergence, intrinsic universality, quantum Lorentz boosts (Arrighi et al. 2014), Bulking, etc.

## 2. Target model (to define exactly, not assume)

A **Round-10 QCA model** is declared by:

| Parameter | Options / declaration |
|---|---|
| Local Hilbert space | `H_site = C^d`, `d=2` (qubit), `d=4` (Dirac-like coin), or declared `d` |
| Lattice | infinite line `Z`, ring `Z_N`, open block `{0..N-1}` (and 2D/3D patches where feasible) |
| Dynamics | one-step shift-invariant unitary `U` with finite neighborhood radius `r`, or finite-depth local circuit (layers declared); Heisenberg action on local operators |
| Boundary | periodic / open / zero-padded / infinite; declare if boundary is trivial or reflective |
| Arithmetic | exact rational `Q`, Gaussian rational `Q(i)`, cyclotomic `Q(zeta_m)`, formal power series with exact rational coefficients; floating point only as supporting evidence with declared tolerance |
| Continuum parameters | lattice spacing `a>0`, time step `tau>0`, `c=a/tau` (declared units), Bloch momentum `k`, scaling schedule `a->0`, `tau->0`, `k` near a declared point, fixed macroscopic `x=a*j`, `t=tau*n` |
| Dispersion convention | eigenvalues of the Fourier symbol `U(k)` are `exp(-i omega(k) tau)`; declare branch and band |

The **bridge dictionary** must map: boundary transducers ↔ local QCA potentials/observables and reduced states; causal cones ↔ finite propagation support; composition/coarse-graining ↔ QCA circuit composition/blocking; GF(2)/additive CA ↔ symplectic/Clifford QCA and stabilizer graph tensors; moving objects ↔ localized QCA modes/wavepackets.

## 3. Target results (distinct, do not conflate)

1. **Discrete special-relativistic kinematics:** exact finite propagation/light-cone theorem for local unitary QCA (Heisenberg support of an operator after `t` steps is contained in the radius-`r*t` cone); causal order from influence/commutation; operational no-signaling theorem for spacelike-separated regions; discrete frame/boost transformations on null coordinates (exact rational boosts preserving the light cone, group law, covariance where it holds; exact obstruction to a non-trivial linear boost on `Z^2`).
2. **Continuum Lorentz/Poincaré recovery and obstruction:** scaling limit of QCA symbol eigenvalues with explicit remainder bounds recovering `omega^2 = c^2 k^2 + m^2 c^4 + O((ak)^{2s})` and the standard Lorentz/Poincaré kinematics in a declared limit; group-velocity bound `|v_g|<=c` in the limit; explicit exact obstructions (periodic Brillouin zone, lattice anisotropy, non-existence of finite-dimensional exact representations, no exact Lorentz symmetry at finite `a`, fermion doubling for naive schemes).
3. **Dirac/Weyl-type dynamics from a QCA primitive:** explicit 1+1D Dirac QCA (coin + shift, e.g. split-step/Hadamard walk), exact symbol unitary and eigenvalue expansion; 2+1D Weyl/Dirac and/or 3+1D Dirac QCA construction where feasible; derivation of continuum Hamiltonian `H = c alpha·p + m c^2 beta` with explicit error; exact finite-lattice verification; mass/gap/chirality; correction/obstruction analysis (anisotropy, doublers).
4. **Hilbert-space, tensor/path-sum amplitudes and Born-rule structure:** formal finite-dimensional Hilbert semantics with exact inner product/amplitudes; conditional derivations (assuming declared measurement axioms) of probability rules and exact finite consistency checks (normalization, positivity, no-signaling, tensor-product factorization, covariance); exact finite counterexamples/non-uniqueness results (e.g. dimension-2 measurement assignments; complex vs real witnesses); every axiom vs derived theorem separated.
5. **GF(2)/stabilizer-Clifford subclass:** exact mapping of Clifford QCA Heisenberg dynamics to a GF(2)-linear symplectic representation; reuse of additive-CA rank/Frobenius structure; graph-state/stabilizer normal forms and MPO bond dimensions; exact finite checks and obstructions.
6. **Relativistic objects:** localized QCA modes/wavepackets with group velocity/energy dispersion; velocity addition law (exact obstruction to Galilean addition; relativistic law recovered in the continuum limit); link to Round-9 moving objects and causal speed bounds.

## 4. Required standards

- Every theorem/algorithm states exact model, lattice/boundary, local dimension, arithmetic field, update locality, continuum-limit/scaling schedule, hypotheses, uniformity, and what is assumed vs derived.
- Exact integer/rational/cyclotomic/formal-series arithmetic where claimed; numerical work is supporting only and must declare tolerance/eigenvalue certification.
- Deterministic seeds; bounded searches with explicit caps; never present bounded scans as proofs of continuum/asymptotic claims.
- Labels: `proved`, `independently reproduced`, `numerically supported`, `conjectural`, `refuted`. Preserve negative/obstruction results.
- Each lane owns only its declared directory/test file; commit in its isolated worktree with `core`/implementation, `run_all.py`, `data/results.json`, `manifest.json` (with `results_file`, `results_sha256`, repo-relative `source_sha256` incl. test), `notes.md`, `claims.tsv` (9 columns: `id claim status evidence source assumptions strongest_objection owner round`; `owner=round10-<lane>`, `round=10`, unprefixed ids), and `tests/test_round10_<lane>.py`.
- Independent adversarial replication and primary-source novelty audit are mandatory before final synthesis.
- Up to 20 concurrent swarm agents; redirect or stop a lane after two rounds without progress.

## 5. Milestones (goal tasks ↔ lanes)

- `qca-primitives-model` ← `qca-model`, plus `lean-qca`, `source-audit`.
- `sr-discrete-kinematics` ← `qca-nosignal`, `sr-discrete-boost`, `relativistic-objects`.
- `sr-continuum-recovery` ← `sr-continuum-limit`, `qca-doubling`, `sr-discrete-boost`.
- `qca-dirac-weyl` ← `qca-dirac`, `qca-doubling`, `qm-stabilizer-clifford`.
- `qm-amplitudes-born` ← `qm-hilbert-born`, `qm-stabilizer-clifford`, `qca-entanglement-geometry`.
- `adversarial-novelty` ← `sr-adv`, `qm-adv`, `qca-spec-adv`, `source-audit`.
- `verification-synthesis` ← coordinator: tests, Lean, manifests, `report_round10.md`, docs, push.

## 6. Wave plan

Wave 1 (13 lanes): `qca-model`, `qca-nosignal`, `sr-discrete-boost`, `sr-continuum-limit`, `qca-dirac`, `qca-doubling`, `qm-hilbert-born`, `qm-stabilizer-clifford`, `qca-entanglement-geometry`, `relativistic-objects`, `lean-qca`, `source-audit`, `qca-bench`.
Wave 2 (3 lanes, after wave-1 merge): `sr-adv`, `qm-adv`, `qca-spec-adv`.
