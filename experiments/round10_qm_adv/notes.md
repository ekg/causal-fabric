# Round-10 lane `round10-qm-adv` — independent adversarial replication

Owner: `round10-qm-adv`.  Owned paths: `experiments/round10_qm_adv/`,
`tests/test_round10_qm_adv.py`.

This lane is an independent, fresh-code adversarial replication of the wave-1
quantum-foundations / stabilizer / entanglement results.  It reads the target
lanes' committed `data/results.json` files as **data only** and implements all
arithmetic, linear algebra, circuits and symplectic maps from scratch.  The AST
check in `core.check_independence` enforces that no own source file imports any
target-lane module.

Reproduce from the repository root:

```
python3 -m experiments.round10_qm_adv.run_all
python3 -m pytest -q tests/test_round10_qm_adv.py
```

---

## 1. Conventions (fresh, deliberately distinct where possible)

- **Arithmetic:** exact `Q(i, sqrt(2))`, elements `a + b i + c s + d i s`
  (`s = sqrt(2)`), `a,b,c,d in fractions.Fraction`.  This is an independent
  basis from the target lanes' `a + b z + c z^2 + d z^3` (`z = exp(i pi/4)`).
  `conj()` conjugates `i` only (Hermitian inner product); `conj_s()` conjugates
  `s`; `abs2() = x conj_i(x)` lies in the real subfield `Q(sqrt(2))`;
  `field_norm() = N_{Q(i,s)/Q}(x)` is rational and `inverse()` rationalises
  `s` via `x_s conj_i(u^2 - 2v^2) / N(x)`.
- **State index:** site `q` is digit `q` of the base-`d` index,
  `index = sum_q digit_q d^q` (**site 0 least significant**).  Target
  `round10_qm_hilbert_born` uses site 0 most significant; amplitude
  cross-checks therefore map indices by exact digit reversal.  Probabilities,
  Schmidt ranks, purities and entropies are encoding-invariant.
- **Local gates:** ordered sites `(s_0,...,s_{k-1})`, local index
  `sum_j digit_{s_j} d^j` (first listed site least significant); `CNOT(c,t)`
  has control `sites[0]`, target `sites[1]`.
- **Pauli/Clifford:** packed `v = x | (z << n)`, symplectic form
  `omega((x,z),(x',z')) = x.z' + z.x' (mod 2)`, Heisenberg convention
  `phi_U(P) = U^dag P U`.  Gate symplectic images are **derived** by exact dense
  conjugation of every basis `X_j, Z_j`, not hard-coded.
- **Stabilizer entropy:** for a pure `n`-qubit stabilizer state with Lagrangian
  stabilizer space `L` and cut `A|B`,
  `S(A) = |A| - dim L_A = |A| - n + rank(proj_B L)`; both forms implemented
  independently and required to agree.  Exact dense Schmidt data over
  `Q(i, sqrt(2))` use `rank_Q(zeta8)` and exact purity; flat spectrum is
  certified by `purity == 1/rank`.
- **Classical CA convention:** `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`.
- **Numeric evidence:** only explicit tolerance cross-checks of target numeric
  fields (`tolerance = 1e-12`).  No numeric value is used as a proof.

---

## 2. Exact evidence and own-check totals

Final run (`python3 -m experiments.round10_qm_adv.run_all`) writes
`data/results.json` and `manifest.json`; all own sections are exact and pass
with 0 failures.

| section | checks | notes |
|---|---:|---|
| independence (AST) | 3 | own sources import only stdlib; no target-lane modules |
| arithmetic / gates | 63 | field axioms, norm/inverse, gate unitarity |
| hilbert path-sum | 278 | 192 path-sum/192 direct (T=1..3), 64 local-product; boundary values |
| nonuniqueness + Gleason d=2 | 44 | witnesses A/B, frame-function obstruction, rational grid |
| contextuality magic square | 32 | 512 assignments, products, `P(+1)=(1+<O>)/2` |
| order effects | 10 | Z-then-X vs X-then-Z, non-projective instrument |
| complex vs real | 173 | realification isomorphism, tensor obstruction, phase witness |
| no-signaling (Hilbert + GHZ6) | 71 | static POVMs/local unitaries, 6-qubit ring witness |
| superluminal witness | 14 | 16/25 -> 9/25, local 337/625, cone violations, commutator |
| model conventions | 42 | rational walk symbol eigenvalues, path-sum rows, rule bits |
| Clifford symplectic + locality | 246 | dense-conjugation derivation, 8 models, encoding invariance |
| stabilizer states | 176 | dense Q(zeta8) ranks/purities, 7 tripartite cases, MPO, 525 formula |
| non-Clifford contrast | 21 | exact purity 3/4, ZZ stabilizer, numeric tolerance |
| entanglement bounds | 2595 | 33 Clifford rows, 22 dense state, 9 dense op, counterexamples, bridge scans |
| entanglement profiles | 1546 | 174 profiles, 1518 bound checks, 176 cluster QCA boundary |
| CA graph tensor link | 303 | 16 affine rules N=3, normalization, party-A Born, flattening |
| additive rank / Frobenius | 781 | 448 rank, 320 Frobenius, invertibility/inverse-radius tables |
| Round-9 quotient/relation | 235 | 144 quotient rows, 6 relation tensor tables |
| area-law witnesses | 29 | 10 equality witnesses |
| light-cone convention audit | 7 | forward 594/230/364/0 vs pullback 80/594 failures |
| structural qualifications | 10 | DENSE2 purity equality, slack, entropy lower bound |
| **total** | **6679** | **0 failures** |

Deterministic: no random seeds, no unordered iteration in reported output,
JSON sorted-key with exact field strings.

---

## 3. Target cross-check verdicts (`results.target_crosscheck`)

Target files read (JSON data only): the five wave-1 lanes
`round10_qm_hilbert_born`, `round10_qm_stabilizer_clifford`,
`round10_qca_entanglement_geometry`, `round10_qca_nosignal`,
`round10_qca_model`.

**Verdict summary: 30 replicated, 3 qualified, 0 refuted** across 33 compared
claims (mathematical values).

| claim | verdict | witness |
|---|---|---|
| HB02 | replicated | 8/8 final amplitudes (after digit reversal), computational/boundary/X probabilities, 192/64 counts |
| HB03, HB06, HB07, HB08 | replicated | POVM3 Born values, witness A/B, implied `r_z` 16/25,16/25,144/169 |
| HB04 | replicated | GHZ6 site-0 invariant, site-3 marginal 1/2->1 |
| HB10, HB11 | replicated | magic square signs/expectations; order tables |
| HB12, HB13 | replicated | realification dims 4/8/16/4; complex-phase witness |
| HB14 | replicated | all 16 affine rule tables; 90/102/170 `r_A=2,r_R=3,lambda=2,rank=4` |
| HB15 | replicated | 144 quotient rows; 6 relation tables incl. output marginals |
| S02 | replicated | locality bandwidth/radius/support rows on all 9 models |
| S03, S04, S05 | replicated | 448/320 scans, invertibility table, Rule-150 inverse radii |
| S06, S07, S08 | replicated | dense stabilizer cuts, 7 tripartite cases, MPO, 525 formula |
| S09 | replicated | 24 entropy profiles and crossing costs |
| S10, S11 | replicated | purity 3/4, 1 stabilizer string, numeric values within `1e-12` |
| EG01, EG04 | replicated | 10 equality witnesses; gate operator Schmidt table |
| EG02, EG03, EG08 | replicated | 1440 rank, 384 cone (104/280), 96 flattenings, scaled entropies, tightness |
| EG07 | replicated | nonlocal Clifford/rational, arity-4 gate, factor-of-two |
| N08 | replicated | 16/25->9/25 delta -7/25; local 337/625; supports/commutators |
| MODEL | replicated | symbol traces/dets/eigenvalues at 1,-1,i,-i; path sums -7/50, 21/100+168/625 i |

Qualified findings (details below):

- **EG05** (qualified): all 33 exact rows replicate (33/33 tight), but tightness
  is a finite single-layer-gate observation.
- **EG06** (qualified): all 22 dense state rows and 9 dense operator rows
  replicate exactly (flat 7/22, saturation 11/22 and 9/9), but 6 of 9 operator
  rows have exactly the DENSE2 spectrum by algebraic local-unitary factoring.
- **EG09** (qualified): forward-conjugation results replicate; the general
  containment statement is convention-dependent (see §4.1).

No arithmetic/field-value refutations were found in any compared mathematical
value.  Raw internal check counts reported by target lanes (e.g. HB01 169,
HB02 474, HB03 119, HB04 214, S01 480, S06 94, S02 37/62) are lane-specific
enumerations and are **not** independently reproduced; only the underlying
mathematical values/certificates are cross-checked.

---

## 4. Qualifications, discrepancies and proof-text notes

### 4.1 EG-09 light-cone containment is convention-dependent (exact witness)

- `round10_qca_entanglement_geometry`'s `conjugate_pauli_string` applies gates
  chronologically as **forward conjugation `U P U^dag`**.  Under that
  convention our independent replication of its 594 single-site Pauli tests
  gives exactly: 0 containment failures, 230 saturated, 364 strict, max exact
  support 6, max structural support 6 — matching target EG-09.
- `round10_qm_stabilizer_clifford` S02 declares the **Heisenberg pullback**
  `phi_U(P) = U^dag P U`.  Under the pullback convention, **80 of 594** evolved
  supports fall outside the structural dependency support computed in
  chronological layer order.  Example (open `n=4`, depth 2, `q=1`): pullback
  `X_1` has support `{1,2,3}` while the chronological structural support is
  `{0,1,2}` (dense conjugation confirms `X_1 X_3 Z_2`).
- Reversing the layer order in the structural support computation restores
  containment: 0 failures, with the same 230/364 saturation counts.  The
  containment claim is therefore valid for forward conjugation with
  chronological structural order (and for pullback with reversed order), but
  not as an unqualified statement independent of convention.  Recorded as
  refuted for the unqualified general claim and qualified for EG-09.

### 4.2 Operator-row saturation is algebraically forced (EG-06)

In all six dense brickwork operator rows with exactly **one** crossing DENSE2
gate (four cut choices of open `n=4` at depths 2,3 and two open `n=6` rows),
the whole-circuit reshuffled operator Schmidt spectrum equals the DENSE2
two-qubit operator spectrum exactly (purity
`2915932952323458161/9100814500969140625`, rank 4): every other gate is
supported entirely on one side of the cut and acts as a left/right unitary on
the reshuffled matrix.  The target's `9/9` operator-row "saturation" is thus a
structural consequence of the crossing-gate pattern, not a generic growth law.
The remaining two-crossing rows (ring `n=4`, patch `2x2`) have rank 16 as
reported.

### 4.3 Factor-of-two slack and quantifier caution

- Exact witness: `DENSE2|00>` has state Schmidt rank 2 (at most 1 bit) while
  the DENSE2 operator Schmidt bound is `log2 4 = 2` bits.
- The rational nonlocal-gate state has rank 4 and purity `113569/390625 < 1/2`;
  the certified lower bound is `S >= -log2(purity) = 1.7822151967...`, matching
  target's rounded `1.782215`.  The exact entropy is not algebraic; only
  rank/purity are certificates.

### 4.4 Cross-lane convention differences (resolved, not conflicts)

- **Bit order:** `round10_qm_hilbert_born` uses site 0 most significant;
  `round10_qca_model` and `round10_qca_nosignal` use local indices with the
  first listed site least significant.  All quantitative invariants
  (probabilities, ranks, purities, entropies) agree; amplitudes agree after
  exact digit reversal.
- **CNOT local index:** `round10_qm_hilbert_born` orders the two-qubit basis
  with the first site most significant; `round10_qca_nosignal` uses first site
  least significant.  Both have `sites[0]` as control; our fresh code uses the
  latter and matches the nosignal dense values and the Hilbert-Born circuit
  amplitudes (via state ordering).
- **Heisenberg vs forward conjugation:** see §4.1.

### 4.5 Other proof-text notes

- EG-02/EG-03's `S(A) = rank(O)` identity is correct for the declared uniform
  linear-support graph state (verified by direct exact flattening rank + flat
  purity on 96 small cases), but it is a static graph-code lemma and does not
  assert that arbitrary physical QCA states or boundary transducers have
  entropy equal to quotient bits (target notes already keep this scope
  separation; preserved verbatim).
- HB08's continuum identity `f(n)+f(-n)=1` and non-affinity of `n_z^3` are
  algebraic; the exact rational sample values (16/25, 16/25, 144/169) are
  replicated.  Gleason `d >= 3` remains a cited theorem, not a finite
  verification.
- S08's cluster boundary formula is verified on all 525 cycle/path proper
  contiguous intervals for `N=4..10` and on 176 cluster-QCA intervals; the
  proof sketch is a finite combinatorial parity argument, not an asymptotic
  theorem.

---

## 5. Limitations and open risks

- All evidence is finite exact (`n <= 8`, depth `<= 3`, `w <= 10`, `T <= 8`,
  `N <= 14`, 512 assignments, 594 light-cone tests).  No continuum, asymptotic,
  physical-energy, hardware-runtime or experimental claim is made.
- Dense non-Clifford entropy values for non-flat rational states are rounded
  supporting numbers derived from exact rank/purity; only flat-spectrum
  entropies and exact ranks/purities are certificates.
- Target-lane internal check counts depend on their own enumerations and were
  not reproduced; this lane's own counts are different and reported separately.
- The EG-09 refutation is a convention audit, not a claim that the target lane
  made an internal arithmetic error; under its own declared forward convention
  its numbers reproduce exactly.
- The `F4` implementation assumes an exact algebraic field; a numerical
  floating implementation could differ in edge comparisons, but all
  certificates here are exact rational/algebraic.

**Next step.**  Feed the convention-qualified findings (`U P U^dag` vs
`U^dag P U`, bit-order conventions, and the algebraic-forcing note for EG-06
operator rows) and the exact cross-check tables to the coordinator for the
Round-10 synthesis, and align the entanglement-geometry prose/claims with the
conjugation convention before the final report.
