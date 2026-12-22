# Round-13 lane A1 (`refdom-formalism`) — reference-free domains, particles as morphisms, and the Rule-110 phase-interface witness

**Status labels used:** `proved` (exact arithmetic plus a structural argument or an
exhaustive finite check inside the stated caps), `independently reproduced`,
`numerically supported`, `conjectural`, `refuted`.  Everything in this lane is exact
integer / boolean / rational arithmetic on finite rings plus SHA-256 over declared
deterministic serializations.  There is no floating point, no random sampling, and no
wall-clock dependence.  Bounded scans/tables never imply asymptotic claims.

## 0. Reproduction and owned files

```bash
python3 -m experiments.round13_refdom_formalism.run_all
python3 -m pytest -q tests/test_round13_refdom_formalism.py
```

Owned files:

- `experiments/round13_refdom_formalism/core.py` — ECA/ring primitives, exact
  rule-derived pure-shift background census/selection, canonical rotations, signed
  shifts, SHA-256 helpers, reflection checks.
- `experiments/round13_refdom_formalism/formalism.py` — exact definitions and
  implementation of vacuum phases/domains, phase segmentation, interface bands,
  minimal cellwise piecewise-phase chains, phase-displacement charges and declared
  lifts, morphisms/composition/rewrite grammar, gauge choices, assumption census and
  small exact checks.
- `experiments/round13_refdom_formalism/witness.py` — exact Rule-110 ring-1120
  `[281,302)` shifted-domain certificate, piecewise prediction, interface kinematics,
  hashes and reference-biased vs reference-free comparison.
- `experiments/round13_refdom_formalism/reclassify.py` — data-only parsing of the
  committed Round-11 collision results, exact reconstruction/authentication of all 210
  unresolved Rule-110 entries, and reference-free re-classification.
- `experiments/round13_refdom_formalism/run_all.py` — deterministic driver writing
  `data/results.json` and `manifest.json`.
- `experiments/round13_refdom_formalism/notes.md`, `claims.tsv`,
  `tests/test_round13_refdom_formalism.py`.

`run_all` takes about 3 s on the development machine and writes only files in this lane.

## 1. Definitions and conventions (all declared)

### 1.1 Canonical ECA / ring / background conventions

- **ECA rule:** `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`, `R in 0..255`.
- **Ring:** cell `i` is bit `i` of an integer, cell 0 leftmost, synchronous radius-one
  update with neighbours `i-1,i+1 mod N`.
- **Shift:** `shift_s(w)[i] = w[(i - s) mod p]` (pattern moves right for `s > 0`);
  `shift_row(x,s,n)` is the ring analogue.
- **Background orbit:** a periodic spatial word `w` of minimal spatial period `p` with
  `F_R(w) = shift_s(w)` for a raw `s in 0..p-1`; signed representative in `(-p/2,p/2]`;
  temporal period `L = p/gcd(p,s)`; phase formula `F_R^t(w)[i] = w[(i - s t) mod p]`.
- **Vacuum phase coordinate:** relative to a declared orbit and time origin,
  `phi in Z_p` denotes the phase background row
  `B_t^phi[i] = w[(i - s t - phi) mod p]`.  A **phase domain** is a maximal run of
  cells carrying one phase within a declared window-identification rule
  (Section 1.2).
- **Gauge declarations:** global spatial translation by `k` adds `k` to every domain
  phase; a temporal-origin shift by `tau` adds `s*tau` to every domain phase; every
  charge `Q = phi_right - phi_left (mod p)` is invariant under both.  Reflection is
  **not** quotiented: Rule 110 is not reflection symmetric (`f(001)=1 != f(100)=0`)
  and its ether word is not rotation-equivalent to its reversal (exact checks in
  `small_checks`).

### 1.2 Phase segmentation of a row (declared finite window)

`phase_core_segmentation(orbit, x, n, t, radius)`:

- A cell `i` is assigned phase `phi` iff the length-`p` window centered on it
  (default offsets `-7..+6` for `p=14`) matches `B_t^phi` exactly; otherwise it is an
  interface cell (`matched = -1`).  Because `w` has minimal period `p`, a full-period
  window identifies at most one phase (the good-phase masks are disjoint).
- Maximal cyclic runs of window-identified cells are **phase-domain cores**; the
  cyclic gaps between consecutive cores are **interface bands**.
- Each interface band between left phase `phi_L` and right phase `phi_R` carries
  charge `Q = phi_R - phi_L (mod p)` with declared principal lift in `(-p/2,p/2]`.
  Its `kind` is one of:
  - `simple`: every gap cell matches `phi_L` or `phi_R` and there is a cut `c`
    (all cells left of `c` match `phi_L`, all right match `phi_R`);
  - `nonmonotone_two_phase`: every gap cell matches one adjacent phase but no cut
    exists;
  - `third_phase_or_defect`: at least one gap cell matches neither adjacent phase
    (counted as `foreign_cells`);
  - `zero`: no gap.
  The `simple` classification is independent of the window radius (it is a property
  of the gap bits and adjacent phases); the core interior extent depends on the
  declared window radius.

### 1.3 Exact minimal cellwise piecewise-phase chain

`minimal_phase_chain_segmentation(orbit, x, n, t, min_nonzero_domain_length=1)`:

- Every cell inside the bounding hull `[min D_t, max D_t]` of
  `D_t = {i : x[i] != B_t[i]}` is assigned a declared phase matching its bit; outside
  the hull the outer phase-0 background segment is fixed (declared **outer-hull
  gauge**).  Minimize the number of cyclic phase transitions (**walls**);
  non-zero phase segments must have length at least the declared
  `min_nonzero_domain_length` (phase-0 gaps are unrestricted).
- Exact dynamic programming over the finite ring; ties are resolved deterministically.
  This is an exact optimum for the declared outer-hull model and a declared finite
  cap, not an asymptotic classification.  Short phase segments are allowed and may
  encode interface/morphism structure rather than physical vacuum domains.
- The returned cyclic phase sequence gives interface charges by consecutive phase
  differences; their sum is exactly `0 (mod p)` by telescoping.  With the declared
  principal lift, the sum of lifts is a multiple `w*p`; `w` is reported as the
  lift-dependent **winding** (not a gauge invariant).

### 1.4 Particles as morphisms, composition, rewrite grammar

- A `Morphism(label, source_phase, target_phase, p, charge_lift, velocity, profile)`
  represents an interface/particle `A --p--> B` between vacuum phases; its charge is
  `Q = target_phase - source_phase (mod p)`; the declared lift is checked congruent
  to `Q` modulo `p`.
- `compose_morphisms(first, second)` is defined iff `first.p == second.p` and
  `first.target_phase == second.source_phase` (compatible endpoints `A->B`, `B->C`);
  the result has endpoints `A->C`, charge sum modulo `p`, and exact sum of lifts.
  Incompatible endpoints raise `ValueError`.
- `RewriteRule` gives a small declared collision grammar on endpoint pairs with
  exact endpoint-compatibility and charge-balance checks:
  composition `(0->8, 8->0) -> (0->0)`, splitting `(0->0) -> (0->8, 8->0)`,
  closed-loop annihilation `(0->8, 8->0) -> ()`, and a negative-control rule with
  incompatible endpoints `((0->8),(7->0)) -> (0->0)` that is rejected.  The grammar
  is declared finite; no completeness claim is made.
- **Interface kinematics:** a rational interface velocity `d/q` is represented by
  integer endpoints `e(t) = floor(c0 + d*t/q)`; the endpoint congruence/parity
  constraint is exact: `e(t+q) = e(t)+d` for every verified `t`, and over one period
  `q*e(t) = q*c0 + d*t - r_t` with `0 <= r_t < q`.  For the witness, these checks
  have 0 failures (left `q=2,d=-1`, right `q=3,d=+2`).

## 2. Rule-derived background and Rule-110 ether

`enumerate_pure_shift_backgrounds(110, p_max=14)` exhaustively tests every word of
minimal spatial period `p <= 14` for `F_R(w) = shift_s(w)` and canonicalizes by
lexicographically minimal cyclic rotation.  Exact result: **5 canonical pure-shift
orbits**:

| p | canonical word | raw s | signed s | L |
|---:|---|---:|---:|---:|
| 1 | `0` | 0 | 0 | 1 |
| 4 | `0111` | 2 | 2 | 2 |
| 8 | `00101111` | 5 | 5 | 8 |
| 9 | `001111011` | 3 | 3 | 3 |
| 14 | `00010011011111` | 10 | -4 | 7 |

The unique maximal-period pure-shift orbit is the Rule-110 ether
`w = 00010011011111`, `p=14`, raw `s=10`, signed `s=-4`, `L=7`.  This derives the
ether from the rule alone inside the declared cap `p_max=14`, and matches the
committed Round-11 background data as data
(`round11_data_comparison` in `data/results.json`, recording the Round-11 file
SHA-256 `4cd1bf1530e7d86575ef5f0234bcbd16c8203a7379ada38b2e6d38f5b3b34ccf`).

## 3. Exact Rule-110 ring-1120 shifted-domain witness certificate

Construction (ring `N=1120=80*14`, Rule 110):

- Initial row: `X_0[i] = w[i mod 14]` outside `[281,302)` and
  `X_0[i] = w[(i+6) mod 14]` inside `[281,302)`.  Under the canonical convention
  `shift_phi(w)[i] = w[(i-phi) mod p]`, the inside region is vacuum phase
  `phi = -6 = 8 (mod 14)`; the word lookup offset is `+6`.
- Let `B_t[i] = w[(i - 10 t) mod 14]` and define the **exact piecewise prediction**

  ```
  L_t = floor(281 - t/2) = (562 - t)//2        velocity -1/2
  R_t = floor(302 + 2t/3) = (906 + 2t)//3      velocity +2/3
  X_t[i] = B_t[i]                  for i outside [L_t, R_t)
  X_t[i] = B_t^{phi=8}[i]          for i in [L_t, R_t)
  ```

Exact finite verification (`witness_certificate` in `data/results.json`):

- **Piecewise agreement:** direct exact Rule-110 evolution of `X_0` matches the
  piecewise prediction at **every cell of every row** for all `t = 0..420`:
  `mismatch_rows = 0`, `mismatch_cells = 0`; every cell of every row matches phase 0
  or phase 8 (`phase_union_row_failures = 0`); background phase formula
  `F^t(B_0) = B_t` has 0 failures.
- **Reference-biased defect counts** `|D_t| = |X_t XOR B_t|` at
  `t = 0,84,168,252,336,420` are exactly
  **`11, 67, 123, 179, 235, 291`**, with spans `19,117,215,313,411,509` and cyclic
  defect components `5,26,47,68,89,110`.  The defect detector therefore reports
  linearly growing microscopic defect complexity; a fixed moving window of span
  `<= 80` fails at `T` (`bounded_span_window_fails_at_T = true`).
- **Reference-free description:** at all `421` times the window phase segmentation
  has exactly **2 phase cores** with phases `{0, 8}` and exactly **2 simple
  interfaces** (one expanding domain of phase 8).  `all_times_have_two_cores_and_two_simple_interfaces = true`.
  The growing defect count/span is a phase-frame artifact: the actual objects are two
  simple moving interfaces and one expanding vacuum phase domain.
- **Interface kinematics and endpoint congruences:** left endpoint
  `L_t = floor(281 - t/2)` has velocity `-1/2`, period `q=2`, displacement `d=-1`;
  right endpoint `R_t = floor(302 + 2t/3)` has velocity `+2/3`, period `q=3`,
  displacement `d=+2`; `e(t+q) = e(t)+d` has 0 failures over the verified horizon.
- **Phase-displacement charges:** left interface `phase 0 -> 8`: `Q=8 (mod 14)`,
  principal lift `-6`, velocity `-1/2`; right interface `phase 8 -> 0`: `Q=6
  (mod 14)`, principal lift `+6`, velocity `+2/3`.  Charges are `{6,8}` and sum to
  `14 = 0 (mod 14)`; lifts sum to `0`; their composition closes the loop (`0 -> 0`,
  charge 0).
- **Exact hashes (SHA-256 over canonical serializations; see `data/results.json`):**

  | object | SHA-256 |
  |---|---|
  | initial row `X_0` | `08ac3fb98e9fdc97bb43fd29222ae5dc08cfbb3a8ce25f4b07eb97e0635e7bbe` |
  | final row `X_420` | `9b9f7c72e85053b66799ce052cc587a80d58963b69f20788e8d74d46f68796f1` |
  | spacetime rows `X_0..X_420` | `2fa7f1262c57e9c9467ffab0f5c8ee154a026c057b2d9e86de3106d1dfd089c8` |
  | piecewise prediction rows | same as spacetime rows (`prediction_matches_spacetime = true`) |
  | defect rows `D_0..D_420` | `8da2c89dd15ca20bb1f5913bef54e73656176cc14bc959d932ef11ed6fd7989b` |
  | background rows `B_0..B_420` | `63da16c52f177e8dc00f3dba42c5536b5385eccb15cb5decd29ecb77f690543c` |

## 4. Exact re-classification of Round-11's 210 unresolved Rule-110 entries

Committed Round-11 data are parsed as data only; the file SHA-256 is
`4cd1bf1530e7d86575ef5f0234bcbd16c8203a7379ada38b2e6d38f5b3b34ccf`.  All **210**
unresolved entries were reconstructed exactly from the committed species shapes and
alignment data; the reconstruction reproduces all **four** committed hashes per entry
(initial row, final row, configuration spacetime, defect spacetime):
`210/210` for each hash.  The unresolved entries are exactly the 5 species pairs
`(S05,S03)`, `(06,S03)`, `(S07,S03)`, `(S08,S03)`, `(S08,S04)` (`42` each; all
approaching `2/3` fast + `0` static).

Classification at the declared final time `T=220` with declared caps
`phase_window_radius=7`, `wall_cap_simple=4`, `wall_cap_bounded=8`:

- **Cause counts (mutually exclusive, priority order):**

  | cause | exact criterion | count |
  |---|---|---:|
  | `bare_shifted_phase_domain` | `W_min <= 2` and all window interface gaps simple | **0** |
  | `single_shifted_domain_particle_pair` | exactly 1 shifted-phase core and `W_min <= 8` | **90** |
  | `multi_domain_chain_bounded` | 2 or 3 shifted-phase cores and `W_min <= 8` | **42** |
  | `complex_beyond_wall_cap` | `W_min >= 9` (requires more than declared wall cap) | **77** |
  | `no_shifted_domain_core` | 0 shifted-phase cores at window radius 7 | **1** (`R110-00468`) |

- **How many unresolved entries are explained by coexisting shifted phases / domain
  interfaces:** under the declared criterion (final row admits an exact cyclic
  piecewise-vacuum-phase chain with `<= 8` phase transitions under the outer-hull
  gauge, and the window segmentation shows `>= 1` shifted-phase domain core),
  **132 / 210** entries are explained (90 single-domain particle-pair architectures +
  42 bounded multi-domain chains).  Nested counts: `W_min <= 4`: **77** (`<=4`
  interfaces); `W_min <= 8`: **133** rows (132 with a shifted core + 1 localized
  no-core row); without any wall cap, all **210 / 210** rows admit an exact
  piecewise-vacuum-phase chain (W_min in `3..14`), so 78 entries exceed the declared
  bounded morphism model (`77` beyond wall cap + `1` no-core localized residual) and
  require richer morphism/particle content or a larger declared cap.  This is a
  bounded T=220 snapshot statement, not an asymptotic classification.
- **Phase-segmentation content (window radius 7):** nonzero shifted-phase core count
  distribution: `0:1, 1:90, 2:60, 3:59`; nonzero core phase sequences
  `(8,):90, (2,8):35, (4,5):11, (8,2,3):34, (10,4,5):25, (10,4):6, (8,2):8, ():1`;
  interface bands over all 210 entries: `simple: 208`, `third_phase_or_defect: 362`,
  `nonmonotone_two_phase: 27` (597 gaps total); **no entry has all interface gaps
  simple at T=220** (so no unresolved entry is a purely bare witness-type domain).
  Robustness of nonzero core counts under core-length thresholds `4/7/14` is recorded
  in `distributions.core_min_robustness`.
- **Minimal chain statistics:** `W_min` distribution
  `3:5, 4:72, 5:19, 6:16, 7:16, 8:5, 9:20, 10:15, 11:17, 12:16, 13:6, 14:3`;
  internal phase-0 segments occur in 86 rows (one) and 20 rows (two), indicating
  separated phase-domain/interface sub-structures inside the residual hull.  All
  **210/210** exact chains have charge sum `0 (mod 14)`.  Under the declared
  principal lift `(-7,7]`, winding distribution (lift-dependent, not gauge invariant)
  is `0:114, 1:60, -1:28, -2:5, 2:2, -3:1` (total winding 23).
- **Representative witnesses** (full records in `data/results.json`):
  - `R110-00137` (`S05+S03`, scale 0): `multi_domain_chain_bounded`, W=4, phases
    `[0,8,2,8]`, 2 shifted cores `(2,8)`; charges sum 0 mod 14.
  - `R110-00138` (`S05+S03`, scale 1): `single_shifted_domain_particle_pair`, W=5,
    1 shifted core phase 8.
  - `R110-00353` (`S07+S03`, scale 0): `complex_beyond_wall_cap`, W=12, 2 shifted
    cores `(4,5)`; interface content requires more than the declared 8-wall cap.
  - `R110-00468` (`S08+S03`, scale 1): `no_shifted_domain_core`, W=6, four short
    nonzero segments (max length 12), no window-identified shifted domain core.
  - The bare witness-type cause (`W_min<=2`, all gaps simple) has **no** unresolved
    Round-11 entry at T=220; the Rule-110 ring-1120 user witness is its explicit
    example (Section 3, W_min=2 at every verified time).

## 5. Axiom/assumption census and declared gauge choices

The machine-readable census is `assumption_census` in `data/results.json`:
A1 rule/ring convention; A2 periodic ring boundary and declared sizes; A3 rule-derived
pure-shift background `p<=14` (non-pure-shift temporal cycles out of scope); A4 phase
coordinate `X_t[i]=w[(i-s t-phi) mod p]` and `Q=phi_right-phi_left (mod p)`;
A5 principal lift in `(-p/2,p/2]` and lift-dependent winding; A6 gauge group
(global spatial translation and temporal-origin shift) with reflection excluded for
Rule 110; A7 segmentation window radius 7 and gap-kind definitions; A8 outer-hull
gauge and declared wall caps `4/8`; A9 morphism endpoint composition and finite
declared rewrite grammar; A10 scoping/model milestone: no closure theorem, no
asymptotic or physical/energy interpretation.

Exact small checks (`small_checks` in `data/results.json`, all passed): canonical
minimal rotation and shift identity; phase formula recurrence for all 14 phases and
7 times; segmentation translation covariance and charge invariance over all 14 shifts;
composition closure, charge/lift additivity, charge associativity and rejection of
incompatible endpoints; witness charge balance `8+6=0 mod 14`, lifts `-6+6=0`, closed
loop composition; rewrite grammar positive rules valid and negative-control invalid;
gauge invariance under spatial translation and temporal-origin shift; reflection
symmetry false and reflection not quotiented.

## 6. Limitations and open next step

- All evidence is exact but **bounded**: background census `p<=14`; witness horizon
  `T=420` on `N=1120`; reclassification at Round-11 `T=220` on `N=980` with declared
  window radius and wall caps.  No asymptotic or unbounded claim is made.
- The minimal phase chain is defined under the declared outer-hull phase-0 gauge and
  permits short phase segments that may encode interface/morphism structure; `W_min`
  is therefore an exact finite-ring phase-segment complexity, not a proof that every
  segment is a physical vacuum domain.  Window-core counts depend on the declared
  window radius (robustness table included).
- The declared rewrite grammar is a finite scoping example; no closure/chemistry
  theorem is claimed in this lane.  Particle/morphism species identification across
  collisions and composition-closure iteration are left to the closure-chemistry /
  domain-simulator lanes.
- Winding is reported only under the declared principal lift; mod-`p` charge balance
  is the invariant quantity.

**Next step:** hand the `Morphism`/`PhaseChain` descriptors and the ring-1120
piecewise-domain certificate to the domain-aware simulator and closure lanes; test
whether morphism chains from the 132 bounded entries compose into the declared
rewrite grammar, and independently replicate the reclassification under alternative
window radii/caps in the adversarial lane.
