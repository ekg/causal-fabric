# Counterexamples (living)

Statuses follow the integrated claim ledger. A row is a counterexample only when a concrete witness falsifies the claim over its stated model.

## Clock/free-clock boundaries

- Round 6 `chain_family(T)`: free-clock cost 0 bits vs time-invariant cost \(\lceil\log_2 T\rceil\) bits — falsifies the assumption that free-clock and time-invariant realizations have equal cost.
- Transient chain \(0^{T-1}1\): one state per layer free-clock vs \(T\) states time-invariant.
- Any explicit clock port must charge phase labels/program; if uncharged, the free-clock subsidy reappears.

## Compressed spacetime prediction

- Naive Rule-90 Frobenius expansion has \(2^{\mathrm{popcount}(T)}\) support; at \(T=2^k-1\) this is \(\Theta(T)\), so support enumeration cannot prove poly\((g,\log N,\log T)\).
- Explicit-row Rule 110 prediction is P-complete for unary \(T\) and PSPACE-complete for binary \(T\) (external literature; source audit needed); poly\((g,\log N,\log T)\) for a universal fixed rule with \(g\approx N\) would contradict P≠PSPACE.
- Nonlinear Rule 110 expanded under tested grammar representations while additive rules compressed; this is an empirical warning, not a hardness theorem.

## Contextual/other collapse boundaries

- Round 3–5 witnesses where cut-identical systems differ in output behavior or under partial observation; response-equality collapse; port-rebundling collapse of Rules 90/102; causal-state count vs minimal generator size separation (2-state HMM, \(q\) causal states).
- Round 6 time-invariant bound, partial-observation strict \(D_{\mathrm{ow}}<C_{\mathrm{arb}}<Q_{\mathrm{lit}}\) witness, and ordering reversals.

Add each new witness with: claim id, model, exact witness, verification file/line, and what assumption/claim it refutes.


## Round-8 selected frontier witnesses (target A and cross-lane negatives)

- **Rt8-A3-edge (refuted unqualified implementation, repaired):** `nvars=0, clauses=[[]]` gives weights `[1,2]`, target `4`, old `B=4` (`target>=B`), word length `N=16`, `T=12`, ones `{0,5,10,15}`; ring Rule 60/90/102 outputs `1` vs SAT/subset parity `0`, cones outside block. Repaired by `B=2^L>max(sum,target)` and empty-formula/empty-clause handling (A3 core, claim `AB-19`). Verification: `experiments/round8_additive_adv/a3_audit.py`.
- **Rt8-A1-edge (refuted unqualified implementation, repaired):** no-gate circuit `n_inputs=2, gates=[], output_var=0`; old `num_vars=1` gave subset parity 1/count 1 vs circuit parity 0/count 2. Repaired by requiring `output_var<n_inputs` and `num_vars=n_inputs` (A1 core, claim `A1-C10`). Verification: `tests/test_round8_additive_theory.py::test_no_gates_edge_allocator_fix`.
- **Rt8-A1-surrogate (prototype only):** early selector-ID collision on `NOT(x1)->2; NOT(x0)->3` gave parity mismatch 1 vs 0; corrected allocator matches, preserved as `A1-C7`.
- **Rt8-C4/C1 (scoped qualifiers):** HIDDEN output traces `HIDDEN,HIDDEN` vs `HIDDEN,0` agree under observation-respecting equality but raw reading differs; `R_h1`/`R_h2` finite-horizon depth profiles give `C_arb=1` vs `C_quot=2/3` and refute C1-7 interface-testing equality as stated; C1 survives only with fixed-context/profile-relative qualifiers.
- **Rt8-B4 (literal claim refutations):** `seed+padding` with `seed=[0,1,0,1]`, pad 0, width 4 is pure periodic (period 2) despite width `<2|seed|`; `encode_slp_description` is not self-contained (builder `[sym0,sym1,cat(0,1)]` gives identical 13-bit description for `root=2` vs `root=0`). H1/H110-ring remains conjectural.
- **Rt8-rule150:** bounded scan is not hardness; Rule 150/105 remain open. No hardness inference from the failed subcube search.

## Round-9 boundary-transducer CRG, frames, objects and boundaries

Exact finite witnesses (full evidence in each lane `data/results.json` and `claims.tsv`):

- **Output convention breaks the additive formula:** next-edge pair `y_t=(x_{t+1,0},x_{t+1,w-1})` mismatches 224/480; witness Rule 90 `w=3,T=0` actual rank 1 vs formula 2 (also Rule 0 `w=2,T=0`: 0 vs 2). One-sided output `y_t=x_{t,0}` mismatches 320/480; witness Rule 102 `w=2,T=0` actual 1 vs 2. Full-state output mismatches 184/480; witness Rule 90 `w=4,T=0` actual 4 vs 2. (`ADD-C5`, `SADV-C2`, `ADV-C8`.)
- **Clamped Dirichlet boundary breaks the formula:** open update then pin both boundary cells to zero; 192/480 mismatches; witness Rule 90 `w=4,T=1` actual rank 2 vs formula 4. (`ADD-C6`, `ADV-C9`.)
- **Fixed-background initial set collapses classes:** Rule 204 (`a=0,b=1,c=0,e=0`), `w=4,T=0`, initial row 0: 1 reachable state vs 4 all-rows quotient classes. (`ADD-C8`, `ADV-C11`.)
- **Trace-only time-slab minimization fails temporal cascade:** Rule 170 `w=4,T1=T2=1`: trace quotient `q=8` vs handoff quotient `q=16`; states 0 and 4 share a trace class but their second-slab traces differ. (`RC-9`.)
- **Naive state-count product equality false:** Rule 90 `4+4,T=1` gives global `q=16` vs product `q=256` (state bits 4 vs 8); 512/512 bounded scan and 228/256 full scan strict. (`RC-10`, `RC-6`.)
- **Dropping intra-block outputs breaks blocking invariance:** Rule 102 `w=4,tau=2,L=4` full-output blocked rank 4 vs block-boundary-only (`y_0,y_2`) rank 3. (`H-006`.)
- **Fixed-horizon linear state-bit growth refuted:** Rule 90 `T=1` gives `r(w,1)=4` for `w in {4,8,16,32,64}` (saturates at `alpha*T+2`). **Superlinear state bits refuted:** `r<=w` always; `q=2^w` corresponds to `w` state bits. **Universal strict minimization refuted:** Rule 90 `w=1` all `T` and `w=2` all `T` have `r=w`. (`H-015`–`H-017`.)
- **Cross-lane qualifications:** `H-020` paraphrase "saturated sufficient condition `alpha(T-2T_prev)<=2`" is false when saturation means width saturation (Rule 90 `w/2=4 -> w=8, T_prev=1 -> T=4`: `r(4,1)=4`, `r(8,4)=8`); post-update convention differs between additive (`C A^{1..T+1}`) and bench (`C A^{1..T}`); program-bit count differs across declared table encodings; boundary term `open` is ambiguous across lanes (`SADV-C7`–`SADV-C9`). Additive lane proof Case 2 orientation phrase corrected in integration (`a=0,c=1` after reflection; no claim change).
- **Nonlinear quotients are not power-of-two powers:** 37/240 panel rows non-power-of-two; witness Rule 184 (`q=3` etc.). Linear-part additive extrapolation to non-affine rules fails in both directions (260 mismatches; `RB-04/RB-05`). Horizon-3 quotient not always stable (Rule 110 `w=6`: 59->63; `R9NL-05`).
- **Frame/non-invariance refutations:** time-origin invariance fails without time-invariance (2-state time-varying witness `q` 2->1; `F4`); Galilean boost changes minimal state count (2560-case scan; `F7`); coarse-graining does not commute with minimization in general (494/4608 cases; `F13`); one-sided boost maps Rule 60 to mirrored Rule 102 (`F6`); time-doubling does not preserve the affine constant (Rule 15->240; `SS-C14`); exact dyadic rank covariance `r(2w,2T)=2r(w,T)` fails (`SS-C7`); strong H5 fails for open blocks due to boundary anomaly/decimation loss (`SS-C10`).
- **Natural-boundary degeneracy:** the declared additive combined cost selects the single block for 256/256 rules at `N=5,h=3` (no nontrivial boundary), while the same tuple's `program_bits` component selects nontrivial partitions in 1275/3840 cases (`OT-10`, `ADV-13`); greedy coarsening non-confluent (Rule 90 `N=8,T=1`; `NB-08`); cost objective selects different boundaries at same geometry (`NB-06/NB-07`).
- **Object discovery false positives/identifiability:** rigidity alone accepts Rule-90 light-cone edge windows (48 raw / 34 collapsed) but localization filter returns 0 (`object-rule184` claim 11); Rule-110 reference block input bit 0 has zero influence and is unnecessary (`object-rule110` claim 08); "6-bit interface fully functionally used" refuted (claim 13); ether-frame velocity 10 boundary refuted (claim 14); equal economy profiles do not identify cybernetic capability (`OI-08`, `OT-15`); behaviorally equivalent machines can disagree on agency predicates (`OT-13`, `OI-11`); Rule-110 discovered 6 species minimal widths 7,12,12,15,15,16 and 1643/1680 seeds rejected (claims 02, 11, 12).
- **Source-novelty refutations:** broad claims that Round 9 first introduced automatic glider/particle discovery, causal-state/lightcone machines on CA spacetime, CA coarse-graining/RG, cross-scale causal emergence on ECA, or Rule-110/184 particle catalogs are **refuted** (`R9-C43`–`R9-C47`).

## Round-10 QCA / quantum / relativity witnesses

- **Exact Lorentz invariance impossible for finite-range QCA:** any shift-invariant finite-range symbol `U(k)` is a Laurent-polynomial matrix in `z=e^{i k a}`, hence entire and `2π/a`-periodic; exact massive quadratic dispersion has branch points/unbounded branch, massless `ω=c|k|` is non-analytic at `k=0`, and exact signed linear branches require integer `λ` with symbol isospectral to decoupled chiral shifts; for the declared `(4/5,3/5)` split-step family `c4=9/256-(43/2048)y0 ≠ 0` (`C10`, `C09`).
- **Integral lattice Lorentz obstruction:** `diag(lambda,lambda^{-1})` maps `Z²` bijectively to itself iff `lambda∈{±1}`; integral Lorentz group = `{±I,±S}`; rational boosts map `Z²` to `(1/q)Z²`-type finer lattices (exact indices `p q`); modular unit boosts exist on `Z_N` (odd prime count `2(p-1)`) (`B07`–`B11`).
- **Galilean vs Lorentz:** Galilean shear `(t,x)->(t,x-Vt)` does not preserve the null form (`u'v'-uv` deviation exact); `3/5+3/5` gives Galilean `6/5>1` vs Lorentz `15/17`; `1/c` series gives `t'-t=(V²t/2 - Vx)/c² + ...` (`B06`, `B12`, `B13`).
- **Same-layer overlapping gates violate the light-cone bound:** `CNOT(0,1)` then `CNOT(1,2)` in one layer sends support of `X_0` to `{0,1,2}`, outside `C_1({0},1)={0,1}` (`SA08`; N02 hypothesis now explicit).
- **Nonlocal-gate signaling witnesses:** SWAP(0,3) on ring `Z_5` sends `X_0` support to `{3}`; `CNOT(3->0)` changes `P(bit0=1)` by `-7/25` (`N08`, `ADV-04`).
- **Naive finite differences:** central-difference KG `y²=mu²+4 sin²(x/2)` has `x⁴` coeff `-1/12` and at `x=pi` gives `y²=mu²+4 != mu²+pi²`; forward-difference Weyl `y²=mu²+sin²x` has `-1/3` and zone-edge value `mu²` (`C13`, corrected `SA07`); naive Dirac symbols have `2^d` zero modes and net chirality zero (`D03`).
- **Doubling universality claims refuted:** pure translation QCA `U=S` has 2 gap-closing pairs (refutes "all local QCA doubler-free"); massive coined walk with real `0<θ_c<π` has `|cos(ωτ)|<1` throughout BZ (refutes "all have doublers"); 2+1D Weyl QCA has 4 gapless corners (`D12`, `DIA-08`).
- **Born rule not derived from unitarity alone:** dimension-2 assignment `Z=(1,0), X=(1,0)` satisfies positivity/normalisation/additivity but is not Born; rational 3-outcome POVM assignment `(1/2,1/2,0)`; continuous frame function `f(n)=(1+n_z³)/2` continuous, in `[0,1]`, `f(n)+f(-n)=1`, not Born (`HB06`–`HB08`).
- **Real vs complex:** naive real tensor product fails dimension-compatibly: `dim_R R(C⁴)=8` vs `dim_R(R(C²)⊗R(C²))=16`, `dim_R(R²⊗R²)=4` (`HB13`).
- **Relativistic addition fails at finite momentum:** for additive Bloch momentum `k1=k2=k`, `x(2k)-(x(k)+x(k)) = -(129/64)k³+...`; relativistic residual `-(75/64)k³+...`; `3B+A³=-75/128 ≠ 0` (`10`); scaling gives `-(23884/253265) θ²` correction to two-boost addition (`run_all` check), recovered to leading order only.
- **Area-law/cut-bound violations:** nonlocal `CNOT(0→2), CNOT(1→3)` on open `n=4` gives exact Bell pair state rank 4 (2 bits) > naive nearest-neighbour cut bound 1 bit (`EG-07`, `QMA13`).
- **Convention qualifications:** site-0 LSB vs MSB (exact witness `P(bit0=1)=337/625` vs `16/25`), Fourier label `k→-k` (odd quantities flip sign), null-coordinate sign `u=ct+x` vs `u=x-ct` (rest point maps to `±4/5`), gate radius vs diameter, forward `U P U†` vs pullback `U† P U` (80/594 supports outside chronological cone unless layers reversed) (`SA02`, `SA13`, `QMA17/18`).
- **Repaired proof-text witnesses:** qca-dirac Theorem 3 constant `11/24` false at `Ω=π/3` (`1/2-11π²/216<0`), repaired `3/8`; sr-continuum-limit §7.2 sum gives `a·π·ν²=0` not `2b y₁ν²=0`; relativistic-objects degree-12 `velocity_series` corrected by `D+2` guard; sr-discrete-boost `galilean_exceeds_one` strict `>`; sr-continuum-limit `x=pi` central-difference value `mu²+4` (`ADV-10`, `ADV-16`, `ADV-17`, `ADV-23`, `SA07`).
