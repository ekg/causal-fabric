# Round-11 lane B1 (`conservation-laws` / `experiments/round11_conserved`) — exact conserved quantities and effective interaction invariants

**Status labels:** `proved` (exact arithmetic plus structural identity or exhaustive finite check
inside the declared caps), `independently reproduced`, `numerically supported`, `conjectural`,
`refuted`.  Everything in this lane is exact integer, GF(2), GF(p) or rational
(`fractions.Fraction`) arithmetic plus SHA-256 on declared finite rings/tables.  No floating
point, numerical SVD, random sampling or wall-clock dependence is used.

## 0. Reproduction and owned files

```bash
python3 -m experiments.round11_conserved.run_all
python3 -m pytest -q tests/test_round11_conserved.py
```

Owned files:

- `experiments/round11_conserved/core.py` — ECA ring/open primitives, exact GF(2)/Q/GF(p)
  linear algebra, coboundary and exhaustive-ring local additive charge solvers.
- `experiments/round11_conserved/analysis.py` — parsing of the merged Stage-A JSON tables
  (no cross-lane code imports), collision-table rational/modular inference, candidate
  invariant tests with exact witnesses, independent micro replay, and microscopic bridges.
- `experiments/round11_conserved/run_all.py` — deterministic driver writing
  `data/results.json` and `manifest.json`.
- `experiments/round11_conserved/notes.md`, `claims.tsv`,
  `tests/test_round11_conserved.py`.

`run_all` takes about 9 s on the development machine and writes only this lane's files.

## 1. Conventions, inputs and declared caps

Canonical rule/boundary conventions are those of `ROUND11_BRIEF.md`:

- `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`;
- ring cells `0..N-1` with cell `i` = bit `i` of an integer, synchronous radius-one update,
  neighbours `(i-1) mod N`, `(i+1) mod N`; `shift_s(w)[i] = w[(i-s) mod p]`;
- open blocks `0..N-1` with zero padding outside;
- exact species velocity `e/q` = lab cells/step, `e` per period `q`; ether residue
  `(e - s*q) mod p` for pure-shift backgrounds;
- defect `D_t = X_t XOR B_t` relative to the declared background trajectory.

Merged Stage-A inputs read as JSON (exact SHA-256 of the committed files, re-checked at
run time and recorded in `data/results.json["input_provenance"]`):

- `experiments/round11_vacuum_discovery/data/results.json`
  `b78c5886cd406b77b55ecd32362f843a560fbaaebdd159335e6d9b706f041dc4`
- `experiments/round11_object_discovery/data/results.json`
  `ba534c4f878f24b43f32e4e13829242c7b212b0ba69a20a392cb638ead5c438d`
- `experiments/round11_rule110_catalog/data/results.json`
  `703593824e60494a85243857de4c2d44532ffee9ced1e47f48ad33f2ef0d4891`
- `experiments/round11_collisions/data/results.json`
  `4cd1bf1530e7d86575ef5f0234bcbd16c8203a7379ada38b2e6d38f5b3b34ccf`
- `experiments/round11_intrinsic_boundaries/data/results.json`
  `e59794a8ad3245ee50600638fadff20e40737819518ec5549b22570edf3bc936`
- `ROUND11_BRIEF.md` `d44e72c7cae610acbc016d02c65d8ac2fe2250af922c194b18b7a4e726970d06`
- `LANE_BOARD_ROUND11.md` `c960e88e547c5be34eec999f4df225e8e022e471a4c910c680533ae2e2115f3b`

Caps (full machine-readable copy in `data/results.json["caps"]`):
Rule-184 exhaustive ring/open `n=1..12` (8,190 states each); GF(2)-linear invariant
enumeration rules `{54,110,184,90,102,170}` with `n=3..12`; Q local additive charge
support `k<=6` via coboundary linear systems for rules `{184,170,54,110,90,102}` plus
direct-ring cross-check for `{54,110,184}`, `k<=4`, `N=10`; collision-table linear algebra
uses every resolved entry plus controls from the merged tables (210 Rule-110 unresolved
entries excluded and listed); modular nullspaces computed for primes `{2,3,5,7}`; replay
witnesses use each table's own ring/horizon and must reproduce recorded SHA-256 hashes.

## 2. Microscopic invariants

### 2.1 Rule 184 particle number (proved)

Using `f_184(l,c,h) = (l & (1-c)) | (c & h)`:

`f_184(l,c,h) - c = l - l*c + c*h - c`.

Summing over a ring, `sum_i x_{i-1} = sum_i x_i` and
`sum_i x_{i-1} x_i = sum_i x_i x_{i+1}`, so the count difference telescopes to
`P(F(x)) - P(x) = 0`, where `P(x) = sum_i x_i`.  On an open block with zero padding the
left-boundary influx is zero and the right-boundary term loses `x_{N-1}`:

`P(F(x)) = P(x) - x_{N-1}`.

Exact exhaustive checks: local identity over all 8 triples (0 failures); ring `n=1..12`,
8,190 states, 0 failures; open `n=1..12`, 8,190 states, 0 loss-formula failures. Exact open
loss witness: `n=4`, `0001 -> 0000`, particle count `1 -> 0`.  This reproduces the
known Rule-184/ASEP particle-conservation fact (prior `R9-S30`).

### 2.2 Additive/linear GF(2) invariants (exact finite scope + additive theorems)

A functional `a.x = sum_i a_i x_i mod 2` is conserved for every state `x` iff `a` is
orthogonal to the GF(2) span of `{F(x)+x : x in {0,1}^n}`.  We enumerate that span exactly
for `n=3..12` (per rule) and compute its orthogonal complement:

| rule | nullity by `n=3..12` | reading |
|---|---|---|
| 90 | `2,0,0,2,0,0,2,0,0,2` | nonzero iff `3|n` (dim 2); proved for all `n` by the polynomial identity `1+S+S^2` dividing `S^n-1` iff `3|n` |
| 102 | all `0` | no nonzero GF(2)-linear invariant; `F=I+S^{-1}` implies `S a = 0` for an invariant `a`, so `a=0` for every `n` |
| 170 | all `1` | total parity `sum_i x_i mod 2` only; pure shift `S a = a` forces `a` constant (proved for all `n`) |
| 184 | all `1` | total parity, a corollary of exact integer particle-number conservation |
| 54 | `n=4`: `2`, all other `n`: `0` | `n=4` finite-ring artifact: even-site parity and odd-site parity are separately invariant; no nonzero linear invariant for `n=3,5..12` |
| 110 | all `0` | no nonzero GF(2)-linear raw-spin invariant for `n=3..12` |

### 2.3 Local additive charges over Q (exact linear algebra)

Define `Q_phi(x) = sum_i phi(x_i..x_{i+k-1})` on a ring.  Its change is
`sum_i H_phi(x_{i-1}..x_{i+k})` with
`H_phi(w) = phi(F(w_0..w_2),...,F(w_{k-1}..w_{k+1})) - phi(w_1..w_k)`.
`H_phi` telescopes to zero on every ring iff there is a `(k+1)`-site `G` with
`H_phi(w) = G(w_1..w_{k+1}) - G(w_0..w_k)`.  Solving this exact rational system and
quotienting the projected `phi` space by the trivial densities (constants and total
differences `g(prefix)-g(suffix)`) gives:

- Rule 184: one nontrivial charge at every support `k` — the particle-number density
  (`phi(x_0..x_{k-1}) = x_0` after primitive normalisation, i.e. `Q = sum_i x_i`).
- Rule 170: `2^(k-1)` nontrivial charges at support `k` — pure shifts conserve every
  translation-invariant density.
- Rules 54, 110, 90, 102: **zero** nontrivial Q-valued additive densities for `k=1..6`.

Independent finite-ring cross-check: exhaustive rational ring systems with `N=10`,
`k=1..4` for rules `{54,110,184}` agree with the coboundary dimensions in 12/12 cases
(0 failures).  This is not an asymptotic theorem beyond the declared support cap.

### 2.4 Rule 54 and Rule 110 audits (negatives preserved)

- **Rule 54:** the prior exact local charges (`R11-S12` Klobas–Prosen 2022, `R11-S14`
  Prosen 2023; also `R9-S59`) concern 3-state reversible/two-species CA families and
  integrable deformations, not the binary ECA54 raw-spin convention used here.  They are
  not imported.  In binary ECA54, no nontrivial Q local additive density support `<=6`
  exists; GF(2)-linear invariants vanish for `n=3,5..12` (except the `n=4` parity artifact);
  total ones is not conserved (witness `N=4`: `1000 -> 1101`, `1 -> 3` ones).
- **Rule 110:** no GF(2)-linear raw-spin invariant for `n=3..12`; no nontrivial Q local
  additive density support `<=6`; total ones is not conserved (witness `N=4`:
  `1000 -> 1001`, `1 -> 2` ones).  Prior `R11-S10` (Sausedo-Solorio 2010, abstract-level
  read) assigns per-glider values in binary collisions; this lane makes no novelty claim
  for a Rule-110 glider charge and finds no microscopic additive/linear bridge in caps.

## 3. Particle-level linear conservation laws from the merged collision tables

For each rule's testable entries (all resolved collision entries plus negative controls;
Rule-110 unresolved entries excluded and listed explicitly), with species order `s` and
exact rational velocities `v_s = e_s/q_s`, we solve over Q:

1. **Count system** `B w = 0`, `B[e,s] = n_in(e,s) - n_out(e,s)`.
2. **Count+moment system** `B w = 0` and `B diag(v) w = 0` (i.e.
   `sum_s w_s n_in = sum_s w_s n_out` and `sum_s w_s v_s n_in = sum_s w_s v_s n_out`).
3. Modular nullspaces over GF(2), GF(3), GF(5), GF(7), with comparison of GF(2) basis
   vectors to the rational nullspace mod 2.

All primitives are cleared to primitive integer vectors and verified exactly on every
testable entry (checks/failures recorded).  Exact results:

| dataset | testable entries | species | count rank / nullity | count+moment rank / nullity | modular nullities |
|---|---:|---:|---|---|---|
| Rule 110 | 334 collisions + 19 controls (210 unresolved excluded) | 10 (`N01,N02,N03,S01,S03..S08`) | 7 / **3** | 10 / **0** | GF(2,3,5,7) all 3; all 3 GF(2) basis vectors lift to Q |
| Rule 54 | 10 collisions + 6 controls | 4 (`N01,S01,S02,S03`) | 3 / **1** | 3 / **1** | GF(2)=2, GF(3,5,7)=1; one genuine mod-2 torsion charge |
| Rule 184 alternating | 2 collisions + 3 controls | 2 (`S01,S02`) | 1 / **1** | 2 / **0** | all 1; lifts to Q |
| Rule 184 zero | 1 control (no collisions) | 1 (`R184Z-S01`) | 0 / **1** | 0 / **1** | all 1; lifts to Q |

Rule-110 count basis (species order `N01,N02,N03,S01,S03,S04,S05,S06,S07,S08`):

- `b1 = [1,0,0,0,1,0,0,0,0,0]` (emergent `N01` + `S03`)
- `b2 = [0,1,1,0,0,1,0,0,0,0]` (emergent `N02+N03` + `S04`)
- `b3 = [1,1,-1,1,0,0,-1,-1,-1,-1]` (weight `+1` on `N01,N02,S01`, `-1` on `N03,S05..S08`)

All 3 are verified on 334 resolved entries × 3 = 1,002 + controls 19 × 3 = 57, total
1,059 checks, 0 failures.  Adding velocity-weighted equations gives nullity 0: **no nonzero
linear species charge of the resolved Rule-110 table is compatible with both count and
velocity-moment conservation**.  No extra modular charge appears (mod 2/3/5/7 nullity 3).
Because 210 entries are unresolved, these count-only vectors are exact consequences only
of the resolved subtable; they are not claimed for unresolved residuals or beyond caps.

Rule-54: one Q charge `w = [1,0,1,0]` (`R54-N01` and `R54-S02` stationary content), which
also satisfies both count and velocity moments; GF(2) has an extra genuine torsion-only
charge `[1,1,0,1]` (`N01+S01+S03` mod 2) that does not lift to Q.  The naive net-mover count
(`S03-S01`) and lab velocity sum are violated by 8/10 entries.

Rule-184 alternating: count charge `[1,-1]` (`S01` +1, `S02` -1); both count+moment equations
have nullity 0 because `w` is not a simultaneous charge-moment null vector, while the naive
velocity sum is conserved on all 5 testable entries (`+1 + (-1) = 0`).  The signed charge is
the microscopic particle-number residual, as proved next.

Rule-184 zero: single species charge `[1]`; count and count+moment nullity 1.

## 4. Candidate naive / phase / topological invariants and exact violations

Every candidate is tested on all resolved collision entries **and** negative controls; each
violating tag is stored with an exact witness record (`key`, incoming/outgoing species
counts, endpoint defect cells, accounting velocity sums, and all recorded SHA-256 hashes) in
`data/results.json["candidate_invariant_tests"][rule]["witness_index"]`.

Representative exact results (full list in `results.json`):

| candidate | Rule 110 violations | Rule 54 | Rule 184 alternating | Rule 184 zero |
|---|---:|---:|---:|---:|
| naive particle number `sum n_s` | 334/334 collisions | 10/10 | 2/2 | 0/1 control |
| total defect cells (t0 vs T) | 339 (322 collisions + 17 controls) | 10/10 | 2/2 | 0/1 |
| lab velocity sum `sum n_s v_s` | 278/334 | 8/10 | 0/5 | 0/1 |
| ether-frame velocity sum `sum n_s(v_s-s)` | 334/334 | not applicable (non-pure-shift ether) | 2/2 | 0/1 |
| ether residue sum mod `p` | **0** (vacuous: all species residues 0) | not applicable | **0** (vacuous) | **0** (vacuous) |
| period sum `sum n_s q_s` | 334/334 | 10/10 | 2/2 | 0/1 |
| displacement sum `sum n_s e_s` | 182/334 | 8/10 | 0/5 | 0/1 |
| defect-width sum | 334/334 | 10/10 | 2/2 | 0/1 |
| naive signed count | 126/334 | 8/10 | 0/5 (true signed charge) | 0/1 |
| species multiset identity (elasticity) | 334/334 | 10/10 | 2/2 | 0/1 |

Modular residue candidates: Rule-110 `particle_number_mod_2` fails 238/334;
`displacement_sum_e_mod_2` passes but is vacuous (all `e_s` even);
`particle_number_mod_14`, `period_sum_q_mod_14`, `defect_width_sum_mod_14` fail
334/334, and `displacement_sum_e_mod_14` fails 182/334.  For Rule 54, all modular
candidates fail except the dedicated GF(2) torsion charge above.  For Rule 184 alternating,
`particle_number_mod_2`, `period_sum_q_mod_2`, `displacement_sum_e_mod_2`,
`defect_width_sum_mod_2` all pass as reductions/equivalent forms of the particle parity.

**Phase-resolved limitation:** for Rule-110 emergent entries the merged table records no
outgoing phase/anchor vector (`outgoing_phase_vector` empty, `outgoing_anchor_relative_center_vector`
empty), and 210 residuals are unresolved; therefore no phase-anchor additive charge can be
inferred or tested on those entries from the merged data alone.  The ether-frame residue
is identically zero because every discovered species is phase-locked (`e - s q = 0 mod p`),
so it is algebraically determined by species construction, not an independent predictor.

## 5. Micro-replay and particle-to-microscopic bridges

Independent replay (lane-local CA primitives from parsed JSON parameters) reproduces every
recorded hash for selected entries: Rule-110 `R110-00001` (emergent) and `R110-00113`
(annihilation), Rule-54 `R54-00001` and `R54-00005`, both Rule-184 alternating collisions,
and four controls (one per dataset, including control-R184zero-same-R184Z-S01) plus the Rule-184 adjacent-cluster witness (0 hash failures).  Incoming
and outgoing defect-cell counts match recorded accounting exactly.

**Rule-184 alternating bridge (proved under explicit hypotheses).** On a ring with the
alternating background (`p=2, s=1`, `N/2` ones), flipping a background `0` adds one `1`
(`+1`), flipping a background `1` removes one `1` (`-1`).  Every recorded alignment of
`R184-S01` has defect charge `+1` and every alignment of `R184-S02` has `-1` (alignment-
independent, checked).  When incoming/outgoing states are `B_t XOR` disjoint aligned
templates, microscopic `P_t = sum_i x_i` conservation gives exactly
`P_t - P^B_t = n_S01 - n_S02`, the particle-level signed count.  Verified on 5/5 testable
entries (2 collisions + 3 controls), 0 failures; micro replays show constant total ones on
both collision entries.  Hypotheses: exact ring boundary, disjoint template supports,
alignment-independent defect charges, resolved species multiset (unresolved excluded).

**Rule-184 zero bridge:** single-car charge `+1` relative to all-zero background; adjacent
cluster replay conserves two ones at every step (`supports [t-2,t]` for `t>=1`), hashes
match.

**Rule 54 / Rule 110 (no bridge in caps).** For Rule-110 species the total-ones change of
an aligned template is alignment/phase-dependent (e.g. `S01` values `{0,1,3}`, `S02`
`{-6,-5,-2,-1,0,1,2,3,4,8}`, `S05` `{1,3}`), and no microscopic additive Q or GF(2)-linear invariant exists
in caps; total ones changes along replays (`R110-00001`: 558 -> 561; `R110-00113`: 561 ->
560).  For Rule-54, discovered species have alignment-constant template number changes
(`S01 +2`, `S02 0`, `S03 +2`) but total ones is not conserved (`R54-00001` replay:
82 -> 81), and no Q/GF(2) microscopic invariant exists in caps.  Therefore the Rule-54
and Rule-110 particle-level charges are **table-relative exact consequences only**; no
microscopic conservation law bridges them, and extrapolation beyond the tables is
`conjectural`.

**Composition tests (Rule 110):** all 4 testable direct 3/4-body compositions conserve all
3 count-only table charges (12/12 checks); the non-pairwise experiment 5 emits an
unregistered emergent species `EMERGENT(q=7,e=0,w=46)`, so it cannot be checked without
assigning that residual a charge.  This is preserved as an obstruction, not hidden.

## 6. Limitations and open risks

- **Bounded finite checks only.** Every microscopic statement is exact for the declared
  rings/caps; no asymptotic classification of Rule-54/110 invariants is claimed.  Bounded
  negative searches (support `<=6`, `n<=12`) do not prove absence at larger support/size.
- **Unresolved table entries.** 210/544 Rule-110 entries are unresolved growth/complex
  residuals and are excluded from the linear system; count-only charges are certified only
  on the resolved subtable and could be violated by unresolved outgoing content.
- **Emergent-species charges.**  The Rule-110 count-only basis vectors mix known and
  emergent species weights; they do not define charges on known table species alone (that
  restricted system has zero nullity).  They also fail velocity-moment conservation.
- **Phase-resolved data absent.**  Outgoing emergent phases/anchors are not recorded in the
  merged collision table, so phase/topological conservation could not be tested on emergent
  entries.
- **Prior novelty.**  Rule-110 glider collision values are prior (`R11-S10`, abstract-level);
  Rule-54/BBS exact charges are prior (`R11-S12`, `R11-S13`, `R11-S14`, `R11-S19`, `R9-S59`);
  Rule-184 particle conservation is prior (`R9-S30`).  This lane's contribution is exact
  finite certification, explicit negative/obstruction results and the exact bridges, not
  the existence of these concepts.
- **Strongest objection.**  The only strong microscopic bridge is the elementary
  Rule-184 particle-number identity; most "charges" for Rule 110/54 are linear-algebraic
  consequences of a small finite table (and Rule-110 ones fail momentum equations), so
  they must not be presented as physical conserved quantities.

## 7. Next step

Feed the certified Rule-184 signed charge bridge and the exact Rule-110/Rule-54 negatives
to the Stage-B simulator/long-horizon lanes: use only table-relative charges with declared
hypotheses, treat the 210 unresolved Rule-110 entries and unregistered emergent residuals
as explicit simulator coverage exclusions, and test whether any phase-resolved outgoing
data from a later catalogue restores a velocity-compatible Rule-110 charge.
