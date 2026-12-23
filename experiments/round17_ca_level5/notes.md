# Round-17 Wave-3 lane `round17_ca_level5` — Level-V CA-spacetime separation, scoped no-go and causal bridge functional

Owner: `round17-ca-level5` (claim prefix `R17CA5-`). Owned paths:
`experiments/round17_ca_level5/`, `tests/test_round17_ca_level5.py`.
Command: `python3 -m experiments.round17_ca_level5.run_all`.
Test command: `python3 -m pytest -q tests/test_round17_ca_level5.py`.

All central arithmetic is exact: Python integers, `fractions.Fraction`,
GF(2) bit-mask linear algebra and exact integer characteristic polynomials
(Faddeev-LeVerrier over `Z`). **No floating point, no randomness, no wall
clock, no sibling-lane import.** Bounded scans certify only their declared
caps. Status labels: **proved**, **independently reproduced**, **numerically
supported**, **conjectural**, **refuted**, plus explicit "bounded exact"
qualifiers in the claim ledger.

Startup web search response id: `my0aesmydu2ots`. Follow-up novelty search
response id: `my0arhjppgkv0l`. Background source fetches:
arXiv:0804.4447v1 (response `my0ar8v2o1zjmb`) and arXiv:2007.15371v3
(response `my0ar8z3r4dihq`).

---

## 0. What is new relative to `round17_ca` and `round17_regular`

`round17_ca` proved that additive ring-CA spacetime tensors have flat complete
labeled spectra determined by the matroid connectivity `lambda`, that code
duality gives matched-spectrum pairs, and that Rule-150 pairs have different
minimal radius-one depth. `round17_regular` proved all CVZ quantum functionals
on additive CA tensors are functions of the labeled `lambda` profile. Neither
established a causal **cost functional on presentations** with exact value gaps
beyond depth alone, nor a radius-depth/wire tradeoff, nor a scoped no-go for
*all* `B`-factorizable functionals, nor a bounded nonlinear scan.

This lane adds:

1. **Model L5** — an exact layered binary CA-spacetime presentation model with
   seven named axioms A1–A7 and exact integer cost coordinates (depth, radius,
   spacetime volume, gate count, causal-cone input width, causal-cone
   gate-read count, circuit wire count).
2. **Theorem R17CA5-01 (proved, all ring sizes `N`)** — the support-spread and
   circuit wire lower bound: for every additive L5 presentation with layer
   radii `R_s`,
   `rho(p_C) <= sum_s R_s` and
   `Wire(C) = N * sum_s (2 R_s + 2) >= 2 N (rho(p_C) + depth(C))`,
   where `rho(p)` is the ring signed support radius of the transfer polynomial.
   Unlike the Round-17 `ca` unwrapped spread argument, this is valid on the
   wrapped ring for every `N`.
3. **Theorem R17CA5-02** — an explicit minimal-cost **causal bridge functional**
   `C(T) = (D_1, V_1, K_1, W)` with declared axioms B1–B5, exact integer gaps
   on matched-complete-spectrum Rule-150 pairs, and honest wire-cost ties
   recorded rather than hidden.
4. **Theorem R17CA5-03 (scoped no-go)** — no function of the complete labeled
   profile `B(T)` can be a causal bridge functional separating matched-spectrum
   additive CA pairs; a genuine bridge must depend on the presentation beyond
   `B`. Cut-determined prices/CVZ functionals are matched (inherited
   obstruction preserved).
5. **Bounded exact circulant census `N <= 7`** — all `2^N` circulant GF(2)
   transfer matrices: every `lambda`-class has size `<= 2`, every size-2 class
   is exactly a code-duality pair, and new matched-spectrum pairs with differing
   radius-one minimal depth are identified (`N=5 {13,19}`; `N=7 {25,61}`,
   `{37,103}`, `{67,91}`).
6. **Bounded nonlinear ECA scans** — `N=3` all 256 rules `T=1,2,3` (all tensors
   already depth 1; T=1 padded complete-spectrum histogram reproduces R17CA-11);
   `N=4` all 256 rules `T=1,2` (457 tensors, 201 with minimal depth 2; the single
   mixed-depth class left by small cuts is resolved by larger cuts, so no
   cross-depth matched complete spectrum exists at `N<=4` within caps).

**Honest central limit.** No CA pair with matched complete labeled spectra and
a differing *geometric price* is delivered; every separation here is a
declared-model causal/resource separation. The static-to-causal bridge is not
proved through `B`; the support-spread inequality is a bridge on tensor-level
transfer support, not on `B`.

---

## 1. Model L5 (declared axioms and exact cost coordinates)

Machine-readable in `data/results.json["conventions"]["model_L5_axioms"]`.

| axiom | declaration |
|---|---|
| A1 | ring `Z_N` of `N >= 2` binary cells |
| A2 | a presentation `C = (N; R_0,...,R_{tau-1}; f_0,...,f_{tau-1})`: `tau` synchronous layers; layer `s` is a radius-`R_s` local map `f_s : {0,1}^{2R_s+1} -> {0,1}` applied at every cell |
| A3 | boundary tensor `T(C) = sum_{x in {0,1}^N} |x>_{x_0..x_{N-1}} tensor |Phi_C(x)>_{y_0..y_{N-1}}`, `Phi_C = F_{tau-1} o ... o F_0`, amplitudes `1` over `Q` |
| A4 | additive class: every `f_s` is GF(2)-affine, `f_s(z) = sum_k c_{s,k} z_k + e_s`; then `Phi_C(x) = p_C(S) x + b_C` with `p_C = prod_s p_s(S) mod (S^N-1)` |
| A5 | cost coordinates are exact integers as declared below; no real weights |
| A6 | `T` is L5-realizable iff `T = T(C)` for some `C` in L5 (additive or general nonlinear as explicitly stated); minimal costs are minima/infima over presentations |
| A7 | cost coordinates depend only on the layered dependency DAG and arities; invariant under ring dihedral cell relabeling and under leg relabeling transporting `T`; static profile `B(T)` is invariant under output-leg permutations |

Conventions: ECA rule `f_R(l,c,h) = (R >> (4l+2c+h)) & 1`; polynomial bit `k`
is the coefficient of `S^k` in `GF(2)[Z_N] = GF(2)[S]/(S^N-1)`; the circulant
transfer matrix `P_p` has row `i` bit `j` iff `p_{(j-i) mod N} = 1`; composition
is polynomial multiplication mod `S^N-1`. The boundary tensor of an additive
presentation is the 0/1 graph tensor of the code `C_{P_{p_C}}`.

Exact cost coordinates for a presentation `C`:

* depth `tau(C) = tau` (depth `0` = identity presentation `T_id = sum_x |x>|x>`
  with all costs `0`);
* max radius `R(C) = max_s R_s`;
* spacetime volume `V(C) = N * tau(C)`;
* gate count `G(C) = N * tau(C)`;
* causal-cone input width `W_in(C) = min(N, 1 + 2 * sum_s R_s)`;
* causal-cone gate-read count `K(C) = sum_{l=0}^{tau-1} (1 + 2*sum_{s=tau-l}^{tau-1} R_s)`;
  for constant radius `R`: `K(R,tau) = tau + R*tau*(tau-1)`, so `K(1,tau) = tau^2`;
* circuit wire count `Wire(C) = N * sum_s (2 R_s + 2)` (each cell-update gate
  reads `2R_s+1` inputs and writes `1`).

Minimal-cost functionals on the additive L5 class: `D_1(T)` = minimum
radius-one depth; `V_1(T) = N D_1(T)`; `K_1(T) = D_1(T)^2`; `W(T)` = minimum
`Wire(C)` over all additive L5 presentations; `C(T) = (D_1,V_1,K_1,W)`.

---

## 2. Theorem R17CA5-01 (proved, all `N`): support-spread and wire lower bound

**Statement.** Let `C` be an additive L5 presentation on the `N`-ring with
layer radii `R_0,...,R_{tau-1}` and transfer polynomial
`p_C(S) = prod_{s<tau} p_s(S) mod (S^N-1)`. Define the ring signed support
radius `rho(p) = max{min(k, N-k) : k in supp(p)}` (extended operators fix a
canonical exponent `0 <= k < N`; `rho(1)=0`). Then

```
(i)   rho(p_C) <= sum_{s<tau} R_s ;
(ii)  Wire(C) = N * sum_s (2 R_s + 2) >= 2 N (rho(p_C) + tau(C)) ;
(iii) for uniform radius R, tau*R >= rho(p_C), and for non-identity T(C),
      Wire(C) >= 2 N (rho(p_C) + 1) ;
(iv)  the depth-0 identity presentation has p_C = 1, rho = 0, Wire = 0.
```

**Proof.** Before reduction mod `S^N-1`, each layer polynomial `p_s` is
supported in `[-R_s, R_s]`. Any product term has exponent
`e = sum_s e_s` with `|e| <= sum_s R_s`. Reducing `e` mod `N` and taking the
signed distance `min(r, N-r)` never increases magnitude: if `0 <= e < N` the
signed distance is `min(e, N-e) <= e`; if `e < 0` use `|e|`; if `|e| >= N` then
`min(r,N-r) <= N/2 <= |e|`. Hence every monomial of `p_C` satisfies
`min(k,N-k) <= |e| <= sum_s R_s`, giving (i). Now
`Wire(C) = N sum_s (2R_s + 2) = 2N (sum_s R_s + tau) >= 2N(rho(p_C) + tau)`,
which is (ii). (iii) is the uniform-radius special case; for `tau >= 1` the
lower bound is `2N(rho+1)`. (iv) is immediate. `square`

**Scope warning.** `p_C` is determined by the tensor `T(C)` (the graph code
`C_P` determines `P`), so `rho(p_C)` is a tensor-level algebraic invariant;
it is **not** determined by the complete labeled profile `B(T)`, because
duality partners have different `rho`. This is a causal-support bridge on
tensors, never a spectral-to-causal bridge.

**Exact certificate** (`data/results.json["rule150_resource_table"]`): all
`80` computed `(R, tau)` table entries satisfy both `tau*R >= rho` and
`Wire >= wire_lower_bound`, with `0` failures.

---

## 3. Theorem R17CA5-02: causal bridge functional, axioms and exact value gaps

**Definition.** On the additive L5 class let
`C(T) = (D_1(T), V_1(T), K_1(T), W(T))` be the vector of minimal costs defined
in §1. This is a value in `(Z_{>=0} union {inf})^4`.

**Axioms checked.**

* **B1 (presentation-min and symmetry).** Each coordinate is a minimum over
  all L5 presentations of `T`, hence independent of the chosen realizing
  circuit and invariant under ring dihedral relabeling (cell relabeling carries
  a radius profile to the same radius profile; output-leg relabeling changes
  the presentation only by relabeling). Verified structurally; exact minima are
  computed in `rule150_resource_table`.
* **B2 (nonnegativity and identity).** Coordinates are nonnegative integers;
  the depth-0 identity presentation has `C(T_id) = (0,0,0,0)`.
* **B3 (composition subadditivity).** Concatenating an additive presentation
  of `T_A` after one of `T_B` realizes the composed transfer polynomial
  `p_A p_B` with depth `tau_A + tau_B`, radii concatenated, and wire cost the
  sum. Hence each coordinate of `C` is subadditive under composition.
* **B4 (static blindness / exact separation).** The Rule-150 matched-spectrum
  pairs below have `B(T_A) = B(T_B)` (exact `lambda` equality on every checked
  cut) and `C(T_A) != C(T_B)`.
* **B5 (bridge inequality).** `W(T) >= 2 N (rho(p_T) + 1)` for every
  non-identity additive graph tensor (R17CA5-01). On the computed table all
  entries satisfy it, and for the displayed examples `W` attains the bound.

**Exact integer values** (from `rule150_resource_table`, all search over
GF(2)-linear radius-`R` presentations with `tau <= 16`):

| pair | member | `D_1` | `V_1` | `K_1` | `W` (`argmin (R,tau)`) | `rho` |
|---|---|---|---|---|---|---|
| `N=5, T=1 vs 2 (d=3)` | `T_{150,5,1}` | 1 | 5 | 1 | 20 `(1,1)` | 1 |
| | `T_{150,5,2}` | 2 | 10 | 4 | 30 `(2,1)` | 2 |
| `N=7, T=1 vs 6 (d=7)` | `T_{150,7,1}` | 1 | 7 | 1 | 28 `(1,1)` | 1 |
| | `T_{150,7,6}` | 6 | 42 | 36 | 56 `(3,1)` | 3 |
| `N=7, T=2 vs 5` | `T_{150,7,2}` | 2 | 14 | 4 | 42 `(2,1)` | 2 |
| | `T_{150,7,5}` | 5 | 35 | 25 | 42 `(2,1)` | 2 |
| `N=8, T=1 vs 3 (d=4)` | `T_{150,8,1}` | 1 | 8 | 1 | 32 `(1,1)` | 1 |
| | `T_{150,8,3}` | 3 | 24 | 9 | 64 `(3,1)` | 3 |
| `N=10, T=1 vs 5` | `T_{150,10,1}` | 1 | 10 | 1 | 40 | 1 |
| `N=11, T=1 vs 30` | `T_{150,11,1}` | 1 | 11 | 1 | 44 | 1 |
| `N=13, T=1 vs 20` | `T_{150,13,1}` | 1 | 13 | 1 | 52 | 1 |

For the partner at `N=10,11,13` the minimum wire values are `100, 132, 182`
computed from the declared table (see `results.json` for the full per-radius
table and the `None` entries beyond the depth cap). **Honest ties:** at
`N=7, T=2 vs 5` and `N=7, T=3 vs 4` the minimum wire costs tie exactly (`42`
and `56`) while `D_1, V_1, K_1` still separate; the `N=8, T=2` pair is a
trivial self-pair (`d=4`, `mask_A = mask_B`). Resource separation therefore
depends on the declared coordinate; no universal dominance in every coordinate
is claimed.

**Static vs causal distinction.** `B(T)` is a static boundary spectral
profile. `D_1,V_1,K_1,W` are declared causal-presentation costs. Matched-
spectrum examples show `B` cannot determine `C`; R17CA5-01 links `W` to the
transfer-polynomial support radius `rho`, a tensor-level invariant not
determined by `B`. No static-to-causal bridge through `B` is asserted.

---

## 4. Theorem R17CA5-03 (scoped no-go): no `B`-factorizable causal bridge

**Statement.** Let `F` be any functional of the complete labeled profile
`B(T)` on the additive ring-CA class (in particular any CVZ quantum functional
`F_theta`, any flattening rank or entropy, or any cut-determined price
`sum_U a_U lambda(U)` with `a_U >= 0`). If `B(T_1) = B(T_2)`, then
`F(T_1) = F(T_2)`. Consequently no such `F` can equal a causal cost coordinate
that differs on the matched-spectrum Rule-150 pairs (e.g. `D_1`, `V_1`, `K_1`,
`W` above); in particular no `B`-factorizable functional is a causal bridge
functional in the sense of R17CA5-02 B4.

**Proof.** Immediate from `B(T_1)=B(T_2)`; exact certificates show
`B(T_{150,N,T}) = B(T_{150,N,d(N)-T})` on all cuts at `N=5` (`1022` cuts) and
`N=7` (`16382` cuts), and sampling/duality covers `N=8,10,11,13`; the exact
gaps in §3 then prevent equality. For cut-determined prices, equality of
`lambda` on every cut forces every nonnegative linear combination to match
(Round-16 matched-cut obstruction, cited via `R17CA-15` O1 and `R17REG-09`).
`square`

**What is *not* claimed.** Whether an admissible **non-cut-determined**
geometric price separates some matched-profile CA pair remains open (gap O3).
This is not an impossibility theorem for arbitrary causal models.

---

## 5. Exact spectrum certificates (`R17CA5-06`, independently reproduced)

For additive tensors the complete labeled spectrum is flat with rank
`2^{lambda(A)}` and eigenvalue `2^{-lambda(A)}` by the cited R17CA-01/R17CA-02
theorem. In-lane we certify:

* `lambda` equality between the two depths of every Rule-150 pair:
  * `N=5`: all `1022` nonempty proper cuts, `0` mismatches for `T=1 vs 2`;
  * `N=7`: all `16382` cuts, `0` mismatches for `T=1 vs 6`, `2 vs 5`, `3 vs 4`;
  * `N=8,10,11,13`: deterministic first `400` sampled cuts each, `0` mismatches;
  * exact transfer identity `P^T * P^{d-T} = I` and `P^{d(N)} = I` checked.
* Exact integer Gram certificates on `12` declared `N=5` spot cuts (min side
  `<= 3`) for both `T=1` and `T=2`: `rank_Q(G) = 2^lambda`,
  `G^2 = 2^{5-lambda} G`, and exact charpoly
  `(x - 2^{5-lambda})^{2^lambda} x^{size-2^lambda}`; `0` mismatches. These are
  exact rational/GF(2) flat-spectrum certificates for the matched pair.

**Scope.** `N>7` spectral equality is certified on samples plus the cited
analytic duality theorem, not exhaustive over all cuts.

---

## 6. Bounded exact censuses

### R17CA5-04: all circulant GF(2) transfer matrices, `N <= 7`

For each `N in {2,...,7}` enumerate all `2^N` circulant matrices (all linear
ring CA rules of any radius), compute the labeled `lambda` profile on one
representative per complement cut pair, classify, and check duality
`P -> (P^T)^{-1}` when invertible.

| `N` | matrices | `lambda`-classes | class-size histogram | size-2 pairs | all pairs duality? | pairs with different radius-one depth |
|---|---|---|---|---|---|---|
| 2 | 4 | 4 | `{1:4}` | 0 | yes | none |
| 3 | 8 | 8 | `{1:8}` | 0 | yes | none |
| 4 | 16 | 16 | `{1:16}` | 0 | yes | none |
| 5 | 32 | 27 | `{1:22, 2:5}` | 5 | yes | `{13,19}`: depths `(2,1)` |
| 6 | 64 | 58 | `{1:52, 2:6}` | 6 | yes | none |
| 7 | 128 | 107 | `{1:86, 2:21}` | 21 | yes | `{25,61}` `(4,3)`, `{37,103}` `(2,5)`, `{67,91}` `(1,6)` |

Interpretation: every `lambda`-class has size `<= 2` and every size-2 class is
exactly a code-duality pair (`0` non-duality pairs), extending the Round-17
`ca` graph-code classification (`n <= 3`) to all circulant matrices `N <= 7`.
New matched-spectrum pairs with different causal cost appear at `N=5` and
`N=7`; mask `67 = S^{-1}+1+S` is the Rule-150 polynomial, pairing with its
dual mask `91` at depths `1` vs `6`. **Bounded only**; the general-`N`
class-size `<=2` statement remains open (R17CA-16(i)).

### R17CA5-05: nonlinear radius-one ECA scans, `N <= 4`

* `N=3`, all `256` rules, `T in {1,2,3}`: across all depths there are exactly
  `256` distinct tensors and every one already occurs at `T=1` (minimal-depth
  histogram `{1: 256}`); hence no minimal-depth separation exists at `N=3`.
  At `T=1` the complete padded-spectrum census has `72` classes with histogram
  `{2:16, 4:56}` (31 canonical cuts), reproducing the R17CA-11 histogram.
* `N=4`, all `256` rules, `T in {1,2}`: `457` distinct tensors, minimal-depth
  histogram `{1:256, 2:201}`. The filter cuts with `min(|A|,|A^c|) <= 2` yield
  `162` signature classes with exactly **one** mixed-depth class (depth-1
  rules `90,165`; depth-2 tensors from rules `60,102` and `153,195`). The full
  `127`-canonical-cut profile splits that class into two same-depth classes,
  with exact distinguishing cut mask `21` (`rank 4` vs `2` and exact
  characteristic polynomials recorded). Therefore no cross-depth matched
  complete-spectrum pair exists at `N=4` up to `T=2`.
* **Honest limit.** Both are finite bounded scans; nothing is claimed for
  `N >= 5` or unbounded `T`.

---

## 7. Obstruction and gap register (O1–O8)

Machine-readable in `data/results.json["obstruction_register"]`.

* **O1 (proved scoped no-go).** No `B`-factorizable functional on the additive
  ring-CA class can be a causal bridge functional separating matched-spectrum
  pairs (R17CA5-03).
* **O2 (inherited obstruction).** Every cut-determined price
  `sum_U a_U lambda(U)` (`a_U >= 0`) and every CVZ quantum functional on
  additive CA tensors is matched on matched-profile pairs (`R17CA-15` O1;
  `R17REG-09`).
* **O3 (honest gap).** No CA pair with matched complete labeled spectra and a
  differing admissible geometric price was found; all delivered separations
  are causal/resource-cost separations. Non-cut-determined price separation is
  open.
* **O4 (bounded negative).** Nonlinear `N<=4` exact scans found no cross-depth
  matched-complete-spectrum pair; no claim for `N>=5`.
* **O5 (bounded caps).** Radius-depth table uses `tau <= 16`; `None` means not
  found within the cap, not impossibility. Circulant census bounded `N<=7`.
* **O6 (open generalisation).** General-`N` graph-code/circulant
  `lambda`-class size `<= 2` is open.
* **O7 (scope warning).** R17CA5-01 relates wire cost to transfer-polynomial
  support radius `rho`, which is not determined by `B`; it is not a spectral
  bridge. Static restriction is never identified with causal complexity.
* **O8 (conditional dependency).** Euclidean/GP-type geometric prices are not
  evaluated here; where referenced they stay conditional on the Round-16
  source Euclidean Theorem 1.1 chain (`R17CA-15` O6).

Open questions: non-cut-determined price separator on matched CA pairs;
nonlinear matched pairs at `N>=5`; general-`N` circulant class rigidity;
attainment of the R17CA5-01 wire lower bound by nonuniform radius profiles.

---

## 8. Source and novelty audit

* Startup web search (`my0aesmydu2ots`) and follow-up search
  (`my0arhjppgkv0l`) surfaced classical/background context only:
  * Schlingemann, "On the structure of Clifford quantum cellular automata",
    arXiv:0804.4447v1 (2008), DOI 10.1063/1.3005565 (fetched abstract, response
    `my0ar8v2o1zjmb`): Clifford QCA are induced by symplectic cellular
    automata; 1D translation-invariant stabilizer states from product states by
    one Clifford CA timestep (periodic boundary conditions included).
  * Piroli–Cirac, "Quantum Cellular Automata, Tensor Networks, and Area Laws",
    arXiv:2007.15371v3, Phys. Rev. Lett. 125, 190402 (2020) (fetched abstract,
    response `my0ar8z3r4dihq`): QCA identified with simple tensor networks
    (PEPU) with system-size-independent bond dimension, area laws.
* The search found no primary source reporting the exact matched-spectrum
  minimal-circuit/wire-cost separation table or the all-`N` additive CA ring
  spread/wire inequality; we make no literature-priority claim beyond
  "not found in the consulted sources".
* Internal precursors are cited, not imported: `round17_ca` (R17CA-01/02/04/
  05/06/10/11/15/16), `round17_regular` (R17REG-09), Round-16 matched-cut
  obstruction and conditional Euclidean Theorem 1.1 chain.
* The `B`-matched `N=3` T=1 histogram `{2:16,4:56}` reproduces R17CA-11 as an
  independent padded-spectrum check; no Round-17 sibling statement is
  corrected or refuted.

---

## 9. Reproduction

```
python3 -m experiments.round17_ca_level5.run_all          # writes data/results.json (~13 s)
python3 -m pytest -q tests/test_round17_ca_level5.py      # exact assertions
python3 tools/verify_manifests.py                         # round17_hashes
```

`manifest.json` records `lane = round17_ca_level5`,
`owner = round17-ca-level5`, `round = 17`, `prefix = R17CA5-`, command,
test command, caps, theorem index, results file/sha256/bytes and
`source_sha256` over every owned file plus the test. Deterministic reruns
reproduce `data/results.json` byte for byte.
