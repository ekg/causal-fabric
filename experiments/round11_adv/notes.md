# Round-11 lane C1 (`rule110-adv`) — adversarial replication of the Rule-110 particle-physics pipeline

**Status labels used:** `proved`, `independently reproduced`, `numerically supported`,
`conjectural`, `refuted`.  This lane did **not** import any target-lane module; all
target `data/results.json` files were read as data only and their SHA-256 hashes are
recorded in `results.json["provenance"]`.

## 0. Reproduction and artifacts

```bash
python3 -m experiments.round11_adv.run_all          # writes data/results.json, manifest.json
python3 -m pytest -q tests/test_round11_adv.py
```

Owned files: `experiments/round11_adv/{__init__.py,core.py,ether_catalog.py,interfaces_adv.py,collisions_adv.py,conservation_adv.py,long_horizon_adv.py,simulator_adv.py,run_all.py,notes.md,claims.tsv}`, `experiments/round11_adv/data/results.json`, `experiments/round11_adv/manifest.json`, `tests/test_round11_adv.py`.  `run_all` takes about 14 s on the development machine and writes only this lane.

## 1. Conventions and independent implementation

Same canonical conventions as `ROUND11_BRIEF.md`: `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`; cell `i` is bit `i` of an integer (cell 0 leftmost), synchronous radius-one update with neighbours `i-1, i+1 mod n`; `shift_s(w)[i] = w[(i-s) mod n]`; periodic rings of declared size; open blocks zero-padded; exact integer/boolean/`Fraction`/GF(2)/GF(p) arithmetic and SHA-256 only.  All target caps are read from the target result JSON and recorded in `results.json`; all target manifests were checked against actual file hashes (9/9 match).

Implementation is fresh stdlib code in `experiments/round11_adv/`:
- `core.py`: bitwise ECA ring/open updates for rules 110/54/184/90/102/170 and a generic fallback, shifts, exact row/hash serialisations, species kinematics, artifact loader/hasher.
- `ether_catalog.py`: rule-derived p<=16 pure-shift census, LCG observation selection, bounded seed scan, species witness/hash/width verification, alternative convention tests.
- `interfaces_adv.py`: per-step moving-window transition graph, BFS reachability, exact Moore partition refinement and quotient summaries (window-word and edge-port readouts).
- `collisions_adv.py`: full replay of all merged collision entries/controls, free-XOR onset detection, outcome/outgoing verification, separation-scale consistency, one-step free-flow closure.
- `conservation_adv.py`: exact rational RREF nullspaces, GF(2)/GF(p) nullspaces and lifting, candidate invariant violation sets, GF(2) microscopic invariants, Rule-184 ring/open exhaustive checks, small-support additive Q coboundary solver.
- `long_horizon_adv.py`: independent 24-entry scattering certification, first-contact search, event-driven prediction with certified patch masks (zero lattice steps), direct CA verification to `T_verify=500`, tail recurrence, query predictions to `T=100000`, hypothesis attacks.
- `simulator_adv.py`: reaction-table count/onset/pre-onset/settle-lag cross-check and Rule-110 free-flow closure check.
- `run_all.py`: deterministic driver and verdict/discrepancy ledger.

## 2. Provenance (target artifacts read as data)

All 9 merged Round-11 result files were present and their `manifest.json` `results_sha256` matched actual bytes.  Key hashes:

| lane artifact | SHA-256 |
|---|---|
| `experiments/round11_rule110_catalog/data/results.json` | `703593824e60494a85243857de4c2d44532ffee9ced1e47f48ad33f2ef0d4891` |
| `experiments/round11_collisions/data/results.json` | `4cd1bf1530e7d86575ef5f0234bcbd16c8203a7379ada38b2e6d38f5b3b34ccf` |
| `experiments/round11_conserved/data/results.json` | `092943312117ab09367a2f944d2fd83a8fd2a7974466a2d247dee886dfa4c948` |
| `experiments/round11_simulator/data/results.json` | `11c38ecf3975efd85178c84cb6e12fcb34cf712136bc384d1f137c529439717e` |
| `experiments/round11_rule110_long/data/results.json` | `8eb8a4d0ab288ba6aa5b43f64dabd1f4e277a9138bcb2ccb93600fa3b7a714fe` |

Full SHA-256 values for all 9 artifacts are in `results.json["provenance"]`.

## 3. Item 1 — Rule-110 ether/background discovery and species catalogue

### 3.1 Ether background

Rule-derived and independently verified: word `00010011011111`, `p=14`, `s=10` raw (`signed=-4`), `L=7`; minimal spatial period 14; unique shift `s=10` with `F(w)=shift_10(w)`; `F^7(w)=w`; 98/98 `(i,t)` phase-formula cells match `w[(i-10t) mod 14]`; `word_sha256=3f5e5a5f98ac0abdd6cce0f53f338c24003e6126a49b3abc3cf07adfd9025479`; the long-lane 7-row orbit words match exactly.  Cross-lane occurrences with a shift field (22 of 23 recursively found dicts; one vacuum basin record omits shift fields) all encode p=14, s=10.

**Census p<=16:** own enumeration (s!=0) gives exactly the 4 target candidates (`0111` p4 s2; `00101111` p8 s5 signed -3; `001111011` p9 s3; `00010011011111` p14 s10 signed -4), with exact fields (20 field checks, 0 mismatches).  Our own check count differs from the target `checks` counter (implementation-dependent counter), recorded but not a mismatch.

**Observation selection:** own LCG rows (20 trials, ring 504, horizon 300, window t=200..299) reproduce all candidate scores, per-trial phase offsets and fractions exactly (28 field checks, 0 mismatches); selected word `00010011011111`.

### 3.2 Bounded seed scan

Own bitwise implementation of the declared caps (`L=1..8`, offsets 0..13, ring 1120, horizon 50, span<=16, q<=24, min_rigid=12) reproduces every target count exactly: 7,028 tested, 194 accepted, 6,834 rejected, 1,039 empty at horizon, 12 species; per-length tested/accepted `14/0, 42/0, 98/0, 210/2, 434/11, 882/24, 1778/51, 3570/106`; `rigidity_checks=20168`, `first_shift_checks=237246`, `full_shift_checks=7958`, `full_shift_failures=0`.

### 3.3 Species catalogue (12 species)

`verify_species_catalog` reproduces all witness rings from `first_hit`, evolves to horizon 96, and verifies 730 fields with 0 mismatches across all 12 species: initial-row and 61-row spacetime SHA-256; canonical phase rotation (`canonical_t = t0 + rot`); defect sizes/spans; exact periodic width (`max phase span`) and balanced linear width (exhaustive balanced-schedule search); window anchor/offsets; window words and relative defect support cycles; natural boundary inputs; all six target hash fields; witness whole-ring shift checks; lab velocity and raw ether-frame displacement/residue; reflection of rule 110 = rule 124 with 0 catalogue reflection partners.

### 3.4 Minimal boundary transducers

For all 12 species we independently built the per-step moving-window graph (`q*2^w` state space), BFS-reachable set from the `q` object phase states, and exact Moore partition refinement for both declared readouts.  All 445 field checks match, including exact quotient-state counts, iterations, class-size distributions and **fingerprint SHA-256** (which confirms both the reachable set and the equivalence-class labeling):

| species | q | w | reachable | Q(window) | Q(edge) | iter(w/e) |
|---|---:|---:|---:|---:|---:|---|
| S01 | 3 | 7 | 336 | 336 | 295 | 3 / 7 |
| S02–S07 | 3 | 12 | 8,196 | 8,196 | 6,056 | 3 / 11 |
| S08/S09 | 7 | 15 | 123,851 | 17,693 | 13,284 | 1 / 18 |
| S10–S12 | 3 | 16 | 99,917 | 99,917 | 63,688 | 3 / 15 |

(Natural-transition closure: 44/44 checks, 0 failures.)

### 3.5 Alternative convention tests

- **Ether phase:** rotating the base ether word by all 14 shifts preserves `F(w)=shift_10(w)` (14 checks, 0 failures); rotating each species witness row/background by all 14 shifts preserves canonical shape cycles and `(q,d)` translation (168 checks, 0 failures).
- **Shift-sign flip:** the alternative convention `S_alt_v[i]=x[(i+v) mod p]` gives `F(w)=S_alt_4(w)`, and the phase-lock congruence becomes `e + 4q ≡ 0 (mod 14)` for all 12 species (12/12 pass).
- **Bit-order reversal:** reversing cell order is **not** a symmetry of rule 110: the reversed ether word has no pure-shift witness under rule 110; under rule 124 it has shifts `[4]` (reflection sends rule 110 to 124).  Hash and phase conventions therefore depend on the declared cell order.
- **Velocity reference caveat (qualified):** lab velocity `d/q` is convention-free; exact velocity strings match all 12 species (`str(Fraction)`).  The catalog field `ether_frame.lifted_velocity_exact = 0` is `(signed residue mod p)/q`, not the raw ether-frame drift `(d - s*q)/q`; raw drift is `-28/3` for q=3 species and `-10` for the q=7 species.  Phase-lock (`residue mod p = 0`) itself is correct.

## 4. Item 2 — Collision table replication

All 544 Rule-110 collision entries + 10 Rule-54 entries + 2 Rule-184 alternating entries + 29 negative controls (585 records total) were rebuilt from their declared keys/species/background and evolved directly:

- **All four hashes** (`initial_row_sha256`, `final_row_sha256`, `spacetime_sha256`, `defect_spacetime_sha256`) match for every one of the 585 records.
- **Onset time** from the declared definition (first mismatch between actual defect and XOR of independent free trajectories) matches every entry/control; controls have `None`.
- **Outcome counts:** Rule 110 `{annihilation:96, emergent_resolved:238, unresolved:210, non_colliding(controls):19}`; Rule 54 `{annihilation:2, emergent_resolved:8, non_colliding:6}`; Rule 184 alt `{annihilation:2, non_colliding:3}`; Rule 184 zero `{non_colliding:1}`.
- **Outgoing species:** annihilation entries end with zero defect; every Rule-110 `emergent_resolved` entry's normalized `t=T` defect equals a phase shape of the recorded emergent species (`R110-N01/N02/N03`), and recorded q/e/width/multiset match; unresolved entries retain non-empty final defects.
- **Separation-scale consistency:** 272 Rule-110 alignment-pair groups (plus 5 Rule-54, 1 Rule-184 alt) agree on outcome kind and outgoing multiset; all onset-scaling checks pass exactly (`(onset_1-onset_0)*v_rel == sep_1-sep_0`).
- **Field cross-check:** 8,479 field checks across the four datasets, 0 mismatches.

## 5. Item 3 — Conserved laws and counterexamples

Using our own normalization of the merged tables (all resolved collision entries + controls; unresolved entries excluded and counted), exact rational RREF reproduces every target rank, nullity and basis vector:

- Rule 110: 334 resolved collisions + 19 controls = 353 testable entries; 10 species (`N01,N02,N03,S01,S03..S08`); count system rank 7 / nullity 3 with the exact three basis vectors; count+velocity rank 10 / nullity 0; modular nullities all 3 for GF(2,3,5,7); all 3 target GF(2) basis vectors lift to Q.
- Rule 54: 16 testable (10+6), 4 species, count rank 3/nullity 1, count+velocity nullity 1, GF(2) nullity 2 with one genuine torsion-only vector; Rule 184 alt: 5 testable, nullity 1 count / 0 count+velocity; Rule 184 zero: 1 control, nullity 1.
- All 18 Rule-110 candidate invariant tests match target: exact violation counts and full violating-tag sets for naive particle number (334/353), defect-width sum (334), lab velocity sum (278), ether-frame velocity sum (334), ether-residue mod p (0, vacuous), period sum q (334), displacement sum e (182), signed count (126), multiset identity (334), endpoint defect cells (339), modular candidates (`particle_number_mod_2` 238; `displacement_sum_e_mod_2` 0 vacuous; mod-14 candidates etc).  Same full set comparison for Rule 54 / Rule 184 datasets.  Target witness tags are genuine violations in our computation.
- Microscopic checks: GF(2)-linear invariant table for rules `{54,110,184,90,102,170}` and n=3..12 reproduces all 60 rule/n nullity/rank rows exactly (Rule 110 all 0; Rule 54 only n=4 nullity 2; Rule 90 iff 3|n; Rule 184 constant nullity 1; etc).  Rule-184 particle-number: local identity 8/8, ring exhaustive 8,190 states 0 failures, open block 8,190 states 0 loss-formula failures; naive number-change witnesses (`110: 1000->1001`, `54: 1000->1101`, no change for `184`) reproduced.  Independent exact Q additive-density test for support `k<=3` gives nontrivial dimension 0 for rules 110/54, 1 for rule 184 (support<=6 not re-run; declared smaller scope).  Total conservation field checks 400 + 60 GF(2), 0 mismatches.

## 6. Item 4 — Emergent simulator and long-horizon prediction

### 6.1 Long-horizon replication

- **Background/species:** ether verified as above; declaration arrays exactly match collision-lane species `R110-S06` (`q=3,e=2,width 12`) and `R110-S01` (`q=4,e=-2,width 27`); `R110-S06` cross-references catalog `S05` by shape cycle; `R110-S01` has no catalog match (catalog caps).
- **Species cycles:** for all declared alignments, 280-ring free evolution checks (`2q+1` times and `2q+1` translation checks per alignment) match target 21/21 (S06) and 36/36 (S01) with 0 failures; additional background-phase robustness checks at all 7 temporal phases pass.
- **Scattering table:** all 24 entries (`R110-00221..00244`) reproduce all four committed hashes, outcome `annihilation`, onset, `t_ann`, separation and patch extent relative to left anchor; 24/24.
- **First-contact uniqueness:** own free-kinematics search over 12 alignment phase pairs × 8 declared far separations (96 checks) returns unique key `(1,12,3,9)` at separation 39, 0 failures.
- **Event-driven prediction (no lattice stepping):** own event scheduler finds exactly 3 events at `t=72,181,288` with entry `R110-00235`, completions 129/238/345, identifiers/phases/anchors (mod N) and min-other-particle distances 183/313/202 all matching target; inter-event gaps 52 and 50 (gap requirement 50).
- **Direct verification:** predicted rows (background XOR free templates XOR certified patch masks translated to the event anchor) vs direct CA for `t=0..500`: 501/501 rows bit-identical, 0 mismatches; target `direct_rows_sha256 == predicted_rows_sha256 = 5331fad9...` reproduced exactly; initial row bits/hash and defect hash match.
- **Inductive tail:** at `T_pre=345` the two surviving `R110-S06` particles (anchors 1880,662) reconstruct the direct state exactly; tail anchor distance is 1022 and support masks are disjoint at every phase; direct recurrence `X_{t+3}=shift_2(X_t)` holds for 153/153 checks in `[345,497]`; same 153/153 for predicted rows.
- **Query extrapolation:** independently generated rows from the predicted tail recurrence at `t=500,1000,10000,50000,100000` match all 5 target row hashes and particle lists (`5/5`, 0 mismatches), e.g. `t=100000` hash `711005a8...`.
- **Verdict:** `replicated` conditionally on the declared configuration, finite ring `N=2240`, fixed two-species table and committed exact finite checks.  The induction is valid on those premises; it is not a general Rule-110 prediction theorem.

### 6.2 Simulator-lane cross-check

Recomputed independently from the collision replay: 556 collision entries/onsets, 23,215 pre-onset free-XOR checks (equals sum of all recorded onsets), 346 resolved, 210 unresolved; measured maximum required settling lags `{rule110:80, rule54:1, rule184_alternating:0}` match declared `max_required_lag`; Rule-110 one-step free-flow closure 101/101 checks 0 failures/0 closure failures.  The simulator lane's ten declared configuration traces were not all re-run in this lane; this is a declared coverage qualification.

### 6.3 Hypothesis attacks and minimal counterexamples (proved)

1. **Invalid alignment residue:** one `R110-S06` phase 1 particle with valid residue 12 evolved freely matches template prediction; same shape at invalid residue 13 gives first mismatch at `t=1`, 5 cells (offsets 1008,1009,1012,1014,1015).
2. **Overlapping supports:** two `R110-S06` phase-0 particles at anchors 1000 and 1006 overlap (sum template cells 18, XOR defect 12); XOR-template prediction diverges at `t=1` by 11 cells.
3. **Boundary/ring effect:** on `N=2241` (not divisible by `p=14`) the tiled background has `F(B_0) xor shift_10(B_0)` = 4 cells at the seam (offsets 1,3,4,9); the periodic-ring premultiplied prediction fails.
4. **Catalogue/table coverage:** the approaching pair `(R110-S03,R110-S01)` has 56 committed entries, all `emergent_resolved`, so the long lane's annihilation-only two-species table does not cover it; long negative control 3 independently confirms this.  Species catalogue completeness within caps is **not** established by any lane.
5. Long-lane negative controls 1 and 2 were independently recomputed from the declared perturbations: single-cell perturbation is not decomposable (diff 1 cell at t=0); overlapping valid-alignment pair `(3,4)` has 58 XOR vs 64 sum cells and 26-cell t=0 difference from declared prediction; control 3 outcome counts match.

## 7. Cross-lane discrepancies and qualifications (none refutes a central certificate)

- **D1 identifier clash:** catalog `S01` (q=3,d=2,w=7) equals collision `R110-S05`, not collision/long `R110-S01` (q=4,e=-2,w=27).  Bare-id joins across lanes are invalid.
- **D2 velocity terminology:** `lifted_velocity_exact=0` is residue-lift/q, not raw `(d-s*q)/q`; raw drift is -28/3 (q=3) or -10 (q=7).  Phase-lock statement remains correct.
- **D3 schema details:** catalog `lab_velocity` stores raw `(d,q)` in numerator/denominator (`0/7`) while `exact` is reduced (`0`); `window_anchor_at_t0` is the anchor at canonical time `t_can`, not discovery `t0`.
- **D4 bounded species sets differ:** catalog 12 species (L<=8, span<=16); collision 8 seed species (different caps) + 3 emergent species; sets are not identical.  No exhaustive glider classification is supported.
- **D5 conditional long-horizon proof:** valid on declared premises; our minimal counterexamples show each hypothesis boundary.
- **D6 partial simulator coverage:** reaction-table/free-flow/lag counts recomputed; ten declared simulator traces not all re-run (long-horizon event prediction covers the same central mechanism at larger horizon).

## 8. Counts, caps and limitations

- Total independent field checks: **11,250**; mismatches: **0**; refutations: **0**; verdict ledger: 10 `replicated`, 2 `replicated`-qualified (`alternatives` terminology, `long_horizon` conditional).
- Bounded scopes: catalog ether `p<=16`; seed scan `L<=8/T=50/span<=16/q<=24`; interfaces complete reachable graphs under cap 250,000 (largest 123,851 states, S08/S09); collisions committed rings/horizons (`N=980,T=220` for Rule 110 primary); conservation rules `n<=12`, additive Q support `k<=3` in this lane; long horizon direct verification `T_verify=500`, extrapolated `T=100000` via finite-premise induction.
- No asymptotic claim; no claim of a complete Rule-110 glider catalogue; no physical/quantum/SR claim.  All arithmetic exact; no floating point or numerical SVD.

## 9. Next step

Use the D1 mapping table (`catalog S01->R110-S05`, `S05->R110-S06`, etc.) during integration; normalize cross-lane IDs and velocity/reference-field naming; extend the simulator cross-check to all ten declared configuration traces; and, if a stronger long-horizon claim is desired, extend the certified scattering table to emergent species and search for a closed periodic collision cycle within explicit caps (or certify its absence).
