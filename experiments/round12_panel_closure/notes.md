# Round-12 lane A3 `panel-closure` — closure classification across an ECA panel

Owner: `round12-panel-closure`. Round: `12`.
Files: `experiments/round12_panel_closure/`, `tests/test_round12_panel_closure.py`.

**Evidence type:** exact finite Boolean / integer / rational (`fractions.Fraction`)
enumeration and SHA-256 over deterministic ASCII serializations; **no floating
point**, no wall-clock or unordered-iteration dependence. Every classification is
bounded by the declared finite caps below and never establishes an asymptotic,
unbounded, completeness, physical or continuum claim.

Reproduce from repository root:

```bash
python3 -m experiments.round12_panel_closure.run_all
python3 -m pytest -q tests/test_round12_panel_closure.py
```

The lane consumes the committed Round-12 A1 closure formalism
(`experiments/round12_closure_model`): canonical species representatives/ids,
language state `L`, synchronous update operator `Phi`
(`language.iterate_closure`), direct collision evaluator
(`collision.evaluate_collision_direct`), outcome classes, provenance DAG,
exact rational conservation basis and closure-modality evaluation
(`language.evaluate_closure_modalities`) are imported from A1 unchanged. This
lane implements its own rule-derived background census, general temporal-cycle
background enumeration, primary-background selection, bounded species scan,
exact alignment extraction, multiplicity-aware conservation cross-check,
panel tables, structural lemmas, comparison tables and cap/equivalence
witnesses.

---

## 1. Conventions and exact definitions

* **ECA rule:** `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1` for left, centre,
  right bits `(l,c,h)`.
* **Ring:** cell `i` is bit `i`, cell `0` leftmost, neighbours `i-1, i+1 mod N`;
  `fast_ring_step` is the bitwise truth-table ring update, verified equal to A1
  `core.step_ring` on `806` exact checks (`0` failures).
* **Shift:** `shift_s(w)[i] = w[(i-s) mod p]`; patterns move right for `s > 0`.
* **Background family (declared):** all minimal temporal cycles of `F_R` on ring
  width `p` whose words have minimal spatial period exactly `p`, temporal period
  `L <= L_max`; canonicalized by A1 `core.canonicalize_background_orbit`
  (uniform spatial rotation and temporal origin shift) and deduplicated by
  canonical orbit SHA-256. The declared family includes **general temporal
  cycles**, not only pure-shift ethers; this is required to recover the Rule-54
  ether `0001 -> 1011 -> 0100 -> 1110` (`p=4, L=4`, not pure-shift). A
  pure-shift-only restriction is reported as a convention witness in §5.
* **Primary background selection (rule-derived):** scan at most
  `backgrounds_scan_max` orbits in canonical `(p, canonical_words)` order and
  maximize `(velocity_class_count, species_count, -p, lexicographically smaller
  canonical words)`, where velocity classes are reduced rational lab velocities
  `d/q` of discovered species.
* **Defect and species:** `D_t = X_t XOR B_t` relative to the phase-aligned
  canonical background row `B_t`; rigid localized trajectories are accepted by
  A1 `collision.find_rigid_cycle` (`D_{t+q} = shift_d(D_t)` for at least
  `min_checks` consecutive times, span `<= span_max`, constant defect cells);
  canonical species and IDs come from A1 `core.canonicalize_species`.
* **Alignment:** an exact placement `(phase, anchor_residue mod p)` is valid iff
  placing the canonical phase template on the canonical `B_0` row evolves for
  `max(16, q+2)` steps exactly as the canonical shape/anchor-step cycle.
* **Interaction domain and `Phi`:** ordered species pairs with lab velocity
  `v_left > v_right` (`pair_domain = "approaching_only"`), one separation scale,
  declared collision horizon `48`, ring width rounded up from `160` to a
  multiple of the background period; A1 `Phi` is synchronous over the pre-round
  species set with `minimize=False` (inflationary primary), plus a declared
  `minimize=True` primitive-quotient variant.
* **Conservation:** A1 exact rational nullspace of resolved reaction count
  equations, cross-checked by this lane's multiplicity-aware exact multiset
  nullspace (`outgoing_known + emergent_id` with multiplicity). On the declared
  approaching-only domain the two agree for every rule (`0` mismatches). Under
  an all-ordered self-pair domain A1's deduplicated `outgoing_species` field can
  undercount repeated product ids; this limitation is recorded explicitly.
* **Closure modalities (A1):** primary precedence
  `vacuous > non_closure > hierarchy > strong_closure > weak_closure >
  undetermined_within_caps`; a ruleset with nonzero species but an empty
  declared approaching-pair domain is flagged `interaction_domain_empty`
  (degenerate strong closure: all species share one velocity, so no pairwise
  collision can occur).
* **Wolfram classes:** the `wolfram_class_reported` column contains commonly
  reported qualitative Wolfram classes from Round-11 source metadata
  (`R11-S01`/`R11-S02`); it is reported only for qualitative comparison and is
  **not** derived here and never used as an exact closure predictor.

## 2. Declared panel and finite caps

Panel (13 rules): `[110, 54, 184, 30, 45, 22, 90, 0, 255, 170, 204, 60, 102]`.

Scan caps (`core.SCAN_CAPS`): `p_max=14`, `L_max=12`,
`backgrounds_scan_max=12`, `ring_width_min=128`, `seed_len_max=4`,
`horizon=28`, `q_max=8`, `min_checks=8`, `span_max=14`, full `t0` range.

Collision / closure caps (`core.COLLISION_CAPS`): `pair_domain="approaching_only"`,
`separation_scales=[0]`, `horizon=48`, `max_keys=5000`, `q_max=12`,
`width_max=24`, `ring_width_min=160`, `initial_margin=10`,
`verification_margin=2`, `backward_verify_steps=4`, `residual_window=24`,
`residual_q_max=12`, `residual_min_checks=8`, `residual_span_max=24`,
`max_rounds=3`.

Exact cost totals: `425,958` ring states enumerated across `3,564` canonical
background orbits (`120` orbits actually scanned), `1,300` seed words tested
with `134` accepted, `33` initial species, `35` final raw species (`15` in the
minimized variant), `50` declared final collision keys, `15` closure rounds
total, `8` discovery provenance edges.

## 3. Exact finite per-rule tables (`data/results.json: panel_results`)

| rule | primary background `(p,L,word)` | initial species | raw final | closure verdict | final outcomes (ann/resolved_known/unresolved/foreign) | conservation raw `(rank/nullity)` | minimized species / nullity |
|---|---|---|---|---|---|---|---|
| 110 | `(14,7,00010011011111)` | 2 | 2 | `weak_closure` | 0/0/21/0 | 0/2 | 2 / 2 |
| 54 | `(4,4,0001 cycle)` | 5 | 7 | `weak_closure` | 2/14/4/0 | 7/0 | 5 / 1 |
| 184 | `(2,2,01)` | 6 | 6 | `strong_closure` | 5/4/0/0 | 5/1 | 2 / 1 |
| 45 | `(12,12,000001110011 cycle)` | 1 | 1 | `strong_closure` (domain empty) | 0/0/0/0 | 0/1 | 1 / 1 |
| 22 | `(10,4,0000000101 cycle)` | 3 | 3 | `strong_closure` (domain empty) | 0/0/0/0 | 0/3 | 3 / 3 |
| 170 | `(1,1,0)` | 8 | 8 | `strong_closure` (domain empty) | 0/0/0/0 | 0/8 | 1 / 1 |
| 204 | `(1,1,0)` | 8 | 8 | `strong_closure` (domain empty) | 0/0/0/0 | 0/8 | 1 / 1 |
| 30 | `(1,1,0)` | 0 | 0 | `vacuous` | 0/0/0/0 | 0/0 | 0 / 0 |
| 90 | `(1,1,0)` | 0 | 0 | `vacuous` | 0/0/0/0 | 0/0 | 0 / 0 |
| 0 | `(1,1,0)` | 0 | 0 | `vacuous` | 0/0/0/0 | 0/0 | 0 / 0 |
| 255 | `(1,1,1)` | 0 | 0 | `vacuous` | 0/0/0/0 | 0/0 | 0 / 0 |
| 60 | `(1,1,0)` | 0 | 0 | `vacuous` | 0/0/0/0 | 0/0 | 0 / 0 |
| 102 | `(1,1,0)` | 0 | 0 | `vacuous` | 0/0/0/0 | 0/0 | 0 / 0 |

Closure-status counts: `strong_closure: 5`, `weak_closure: 2`, `vacuous: 6`;
`hierarchy` and `non_closure` are absent at the declared baseline caps and are
realized by explicit cap witnesses in §5. Per-rule tables also record every
background-scan row, canonical background hash, initial species record
(`q,d,velocity,width,shape cycle,anchor steps,occurrences,first hit,alignments,
decomposable flag`), per-round history (`new species ids/widths, outcomes,
conservation rank/nullity, state_hash, projection_hash`), provenance DAG
summary, decomposable/primitive ids, final species records and a compact
`rule_table_sha256`.

### 3.1 Rule-110 closure behavior and obstruction

* Primary ether `00010011011111` (`p=14, L=7, s_raw=10, signed=-4`) is recovered
  from the rule alone; the two discovered species canonicalize to
  `R110-d0db176d2662` (`q=3,d=2,w=7`) and `R110-36c51d6909ef`
  (`q=7,d=0,w=14`).
* Both IDs match the committed A1 Round-11 reconciliation mapping exactly:
  `R110-d0db176d2662 = catalogue S01 = collision R110-S05`, and
  `R110-36c51d6909ef = catalogue S09 = collision R110-S03`.
* The declared approaching domain has `21` keys (`3 x 7` alignment pairs); all
  `21` outcomes are `unresolved` (`0` annihilation, `0` resolved-known, `0`
  emergent, `0` foreign). `Phi` reaches a round fixed point in `2` rounds with
  no new species: **`weak_closure`**. Conservation nullity is `2` (excluded
  unresolved rows only; vacuous on this truncated table).
* This is the bounded counterpart of the committed Round-11 Rule-110 table
  obstruction (`210/544` unresolved, `0` resolved-known elastic entries).

### 3.2 Rule-54 behavior, exact charges and composite caveat

* Primary general temporal cycle `0001 -> 1011 -> 0100 -> 1110` (`p=4, L=4`)
  yields `5` initial species; the two width-6 movers are exact shifted unions
  of primitive width-2 movers (`R54-163254ca09b1`, `R54-446eb0f09127`
  decomposable). The three primitives are the Round-11 species
  `R54-S01` (`R54-17802c6b1eaa`, `q=1,d=-1,w=2`), `R54-S03`
  (`R54-8f61ae9554d1`, `q=1,d=1,w=2`), `R54-S02` (`R54-ae7824a19380`,
  `q=4,d=0,w=4`).
* Round 1 discovers two new stationary species: `R54-2bc507f9e5c7`
  (`q=4,d=0,w=7`) which canonicalizes exactly to Round-11 emergent `R54-N01`,
  and `R54-fb683b83b5ad` (`q=4,d=0,w=8`) which is a bounded extra product of
  this lane's collision domain. Round 2 recomputes all pairs of the enlarged
  species set; Round 3 stabilizes: `weak_closure` (final raw outcomes `2`
  annihilation, `14` resolved-known, `4` unresolved).
* **Conservation:** raw inflationary table (`7` species) has `rank 7, nullity 0`
  (composite species counts add constraints). Minimized primitive/quotient table
  (`5` species) has `rank 4, nullity 1` with exact basis
  `[0/1, 1/1, 0/1, 1/1, 0/1]` over species
  `[R54-17802..., R54-2bc5..., R54-8f61..., R54-ae78..., R54-fb68...]`: this is
  exactly the stationary-content charge on `{R54-N01=R54-2bc5, R54-S02=R54-ae78}`,
  matching the Round-11 basis `[1,0,1,0]` over `[N01,S01,S02,S03]`. The extra
  bounded stationary species `R54-fb68` carries zero weight.
* **Naive observables fail:** on the `7` resolved minimized rows, naive particle
  number fails `7/7` and naive velocity-sum fails `6/7`. Table-relative only;
  no microscopic charge bridge is claimed.

### 3.3 Rule-184 particle/hole and exact microscopic conservation

* Primary alternating background `01` (`p=2, s=1, L=2`) yields `6` raw species:
  `2` primitive width-1 movers (`R184-3748105d3de8` velocity `+1`,
  `R184-d92e18594a01` velocity `-1`, both in the A1 Round-11 mapping) plus `4`
  decomposable width-3 composites. Outcome classes: `9` ordered approaching
  pairs -> `5` annihilation, `4` resolved-known; `strong_closure`.
* **Microscopic bridge (exact):** exhaustive ring check `n=1..8`, `510` states,
  `0` failures: `bit_count(F_184(x)) = bit_count(x)` (telescoping identity).
  Signed background charge `bit_count(X_t) - n/2` relative to the alternating
  background is conserved on widths `2,4,6` for horizon `4` (`336` checks, `0`
  failures, `n/2` ones in every background phase).
* **Table charge equals cell charge:** for every species, compute the signed
  cell flip `sum_{o in shape} (1 - 2*B_0[anchor+o mod p])`. In the raw table the
  unique basis `[-1/2,-1/2,-1,1/2,1/2,1]` is exactly proportional to the species
  cell charges `[-1,-1,-2,1,1,2]`; in the minimized table the basis `[-1,1]`
  equals the two primitive cell charges (`-1` for the `+1` velocity mover,
  `+1` for the `-1` mover). This is an exact finite microscopic bridge between
  the collision-table charge and conserved particle number.

### 3.4 Affine rules, trivial rules and vacuous controls

* Exact affine-rule detection over the 8 local inputs gives affine panel rules
  `{0, 60, 90, 102, 170, 204, 255}` and nonlinear rules
  `{110, 54, 184, 30, 45, 22}`. For every affine rule, the superposition
  identity `F_R(x XOR y XOR b) = F_R(x) XOR F_R(y) XOR F_R(b)` holds on all
  `512` triples of `3`-cell rings (`3,584` checks, `0` failures); every nonlinear
  rule has an explicit recorded witness triple.
* **Affine spreading rules** `90, 60, 102`: no persistent localized species
  within caps (`vacuous`); additive defects expand beyond `span_max` (Rule-90
  light-cone negative control preserved qualitatively, `0` accepted seeds).
* **Affine rigid rules** `170, 204`: eight raw localized species each (all
  decomposable into the width-1 primitive; minimized count `1`), all species
  share one velocity class (`-1` for 170, `0` for 204), so the declared
  approaching domain is empty and closure is degenerate `strong_closure` with
  every species count conserved (`nullity 8` raw, `1` minimized). Superposition
  explains all outcomes.
* **Nonlinear vacuous controls** `30` (and trivial `0, 255`) discover `0`
  species in caps: vacuity does **not** imply linearity, and affine status does
  **not** determine the verdict (affine splits between vacuous `90/60/102` and
  strong `170/204`).

### 3.5 Rule-45 / Rule-22 bounded discoveries and Round-11 comparison

* Under this lane's declared caps and general temporal-cycle backgrounds:
  Rule 45 (background `p=12, L=12, 000001110011`) yields `1` rigid species
  `R45-909fd47e900e` (`q=6,d=6,w=5`, lab velocity `1`), and Rule 22
  (background `p=10, L=4, 0000000101`) yields `3` stationary species
  (`q=4,d=0`, widths `5,11,4`), all with a single velocity class ->
  degenerate `strong_closure`.
* Round-11 object discovery reported `0` species for Rules `22,45,30,90` under
  its stakes (`ring 168, T=30, q<=4`, selected backgrounds). This is a cap /
  background-family difference, not a contradiction: the Round-11 bounded
  negatives remain true under their caps, and this lane records exact bounded
  positive witnesses under its own declared caps. Rules 30 and 90 remain
  vacuous in both lanes.

## 4. Comparison with Round-11 / earlier classification notions

`data/results.json: round11_comparison` contains a 13-row exact table joining
our verdict to: the committed Round-11 vacuum-discovery panel role and
background-class count; Round-11 object-discovery presence/species count;
Round-11 intrinsic-boundaries `C1` values; canonical-ID overlap with the A1
Round-11 mapping; and reported qualitative Wolfram classes.

* **Backgrounds/ethers are not closure:** Rule 90 has `30` canonical background
  orbits in our census (`163` classes at Round-11 `p<=16`) yet is `vacuous`;
  Rule 30 has `6` orbits (`31` at `p<=16`) and is `vacuous`; Rule 184 has `157`
  orbits (`803` at `p<=16`) and is `strong_closure`; Rule 54 has `25` orbits and
  `weak_closure`. Background count/richness does not determine the verdict.
* **Presence of particles is not closure:** `110,54,184` have particles in both
  lanes but split `weak/weak/strong`; `170,204` have particles and degenerate
  strong closure; `90` has many backgrounds but no particles.
* **Intrinsic boundaries agree on exact witnesses:** our species recover the
  Round-11 `C1` objects: Rule-110 glider `q=3,d=2,w=7` and stationary
  `q=7,d=0,w=14`; Rule-54 `q=1,d=1,w=2` (mirror `d=-1` also); Rule-184
  `q=1,d=1,w=1`; Rule-30 spread not localized (`C1` all `null`). Round-11
  identifiability witness `W2` (Rule-110 glider under background `0`: no
  localized rigid object, `best_component_max_hull_width=277`) agrees with our
  background-choice witness (background `0` -> `0` species, `vacuous`).
* **Wolfram classes are not a closure predictor (exact splits):**
  class 1 `{0,255}` -> all `vacuous`; class 4 `{110,54}` -> both baseline
  `weak_closure` (but Rule 54 becomes `hierarchy` or `non_closure` under
  declared cap variants); class 2 `{184,170,204}` -> all `strong_closure`
  (`184` with non-empty domain, `170/204` degenerate empty domain); class 3
  `{30,45,22,90,60,102}` -> `vacuous` for `30,90,60,102` and degenerate
  `strong_closure` for `45,22`. No single class-to-verdict mapping exists.
* Canonical ID overlap: our discovered species include all A1-mapped Round-11
  species for Rules 110 (`2/2`), 54 (`3/3` primitives), 184 (`2/2` primitives);
  our extra species are exactly bounded decomposable composites and the extra
  Rule-54 width-8 stationary product.
* **Exact counterexamples separating classes** (`data/results.json:
  counterexamples` CE1-CE8): affine rules do not imply vacuous (170/204 strong
  vs 90/60/102 vacuous); vacuous does not imply affine (Rule 30); rich
  background families do not imply particles (Rule 90); a baseline
  `weak_closure` fixed point does not prove true closure (Rule 54 cap
  witnesses); Rule-54 naive particle number/velocity sum fail; Wolfram class
  does not determine the verdict; declaring reflection changes Rule-54
  collision counts; and the panel verdict is cap/background-family sensitive.

## 5. Convention dependencies and exact verdict-changing witnesses

`data/results.json: cap_and_equivalence_witnesses` records exact witnesses:

1. **Cap `q_max` (Rule 110):** lowering scan `q_max` from `8` to `4` keeps only
   the moving `q=3` species `R110-d0db176d2662` and excludes the stationary
   `q=7` species. The approaching domain becomes empty (`0` keys) and the
   verdict changes `weak_closure -> strong_closure`. Demonstrates that finite
   `weak_closure` at baseline is a cap-relative statement.
2. **Cap `width_max` (Rule 54):** lowering `width_max` from `24` to `7` turns
   the width-8 product `R54-fb683b83b5ad` into `foreign` on `4` collision rows
   with exact escape witnesses (`q=4, width=8 > width_cap=7`); verdict changes
   `weak_closure -> non_closure`.
3. **Expanded caps (Rule 54):** raising `horizon` `48->64`, `ring_width_min`
   `160->320`, `residual_window` `24->32`, `residual_q_max` `12->16`,
   `residual_span_max` `24->30`, `q_max` `12->16`, `width_max` `24->32`,
   `max_rounds` `3->4` exposes four consecutive growth rounds
   (`2,2,2,3` new species; new widths `[8,14,12,30]` maxima) with final
   `14` species and termination at `max_rounds_cap`: verdict changes
   `weak_closure -> hierarchy`. **Bounded evidence only** (4 finite rounds; no
   unbounded-hierarchy claim).
4. **Background choice (Rule 110):** on the fixed-`0` background the scan finds
   `0` species (`vacuous`) vs `2` species / `weak_closure` on the ether;
   matches Round-11 `W2`.
5. **Background family (Rule 54):** restricting the census to pure-shift
   backgrounds selects the `p=8, s=5, L=8` background `00010111` with `4`
   species, all velocity `+1`, empty approaching domain -> verdict changes
   `weak_closure -> strong_closure`. Thus the choice of background equivalence
   class family (general temporal cycles vs pure-shift only) changes the
   classification.
6. **Equivalence relation — reflection (Rule 54, symmetric rule):** declaring
   species reflection merges the opposite-velocity mirror movers
   `R54-17802c6b1eaa` (`d=-1`) and `R54-8f61ae9554d1` (`d=+1`) into the single
   canonical ID `R54-866334033162`; initial species count drops `5 -> 3`, final
   `7 -> 5`, and final collision counts change from
   `annihilation 2 / resolved_known 14 / unresolved 4` to
   `annihilation 0 / resolved_known 6 / unresolved 2` (primary label remains
   `weak_closure` here because the A1 alignment schema has no orientation field,
   so only canonical-orientation placements enter the domain). This is an exact
   equivalence-sensitivity witness and an identified A1 schema limitation.
7. **Window / readout conventions:** changing the declared readout string in the
   canonical payload changes the Rule-110 species id
   `R110-d0db176d2662 -> R110-d03c0e9d8154` while preserving `q=3,d=2,w=7`;
   the Rule-110 `q=7` stationary species has periodic minimal window width `14`
   versus balanced-schedule width `15`. Both are declared convention fields of
   the A1 canonical species payload.

## 6. Exact checks summary (`data/results.json: checks_summary`)

* `fast_ring_step` vs A1 `core.step_ring`: `806` checks, `0` failures;
  shift convention check passes.
* Affine superposition identity on 3-cell rings: `3,584` checks, `0` failures;
  exact witness triples for all 6 nonlinear panel rules.
* Species canonicalization re-check: `66` checks, `0` failures; `0` species with
  zero valid alignments; `0` seed patch-consistency failures; `0` background
  canonicalization failures.
* Multiplicity-aware conservation cross-check vs A1 stored basis: `0`
  mismatches; `17` basis-vector row checks, `0` failures.
* Non-colliding rows with nonzero residual audit: `0` failures (all baseline
  non-colliding rows absent in the approaching-only domain; no outcome
  misclassification observed).
* Rule-184 particle-number exhaustive checks: `510`, `0` failures; signed
  background-charge checks: `336`, `0` failures.
* Provenance DAG acyclic for every non-vacuous rule (`8` discovery edges total).

## 7. Limitations and honest scope

* Bounded caps only: no asymptotic completeness, no unbounded hierarchy proof,
  no proof that a baseline `strong_closure`/`weak_closure` fixed point persists
  beyond declared scan/horizon/period/span/residual/round caps. Rule-54 cap
  witnesses explicitly show the verdict changing with caps.
* `approaching_only` is a declared interaction domain: same-velocity species
  pairs are omitted and rules with only one velocity class produce degenerate
  `strong_closure` (flagged `interaction_domain_empty`). An all-ordered domain
  would add non-colliding self-pair rows; note the A1 `outgoing_species`
  deduplication caveat recorded in §1.
* Composite species are retained in the primary inflationary `Phi`; their
  presence changes raw conservation nullity (Rule 54 `0` vs minimized `1`).
  Minimized tables are reported alongside; neither is a microscopic conservation
  claim.
* Reflection is not part of the default equivalence; declaring it merges
  opposite-velocity movers and exposes the missing orientation field in A1
  alignments. Readout/window conventions alter canonical ids/widths.
* Rule-45/Rule-22 species are bounded discoveries on higher-period temporal
  backgrounds under this lane's caps; they do not refute Round-11 bounded
  negatives under different caps.
* Wolfram classes are qualitative reported labels, not an exact classification;
  the lane records exact splits showing they do not determine closure.
* No quantum/SR/physics, completed-theory, physical-constant, agency or
  biological-boundary claim is made.

## 8. Next step

Use the exact per-rule closure tables, canonical-ID overlaps, degenerate-domain
flags and cap witnesses as the panel regression fixture for the Round-12
rule-110 closure iterations (`A2`), cybernetic criterion (`B3`), hierarchy lane
(`B4`) and adversarial replication (`C1`/`C2`). In particular: test whether the
Rule-54 bounded hierarchy grows past 4 rounds under larger declared caps
(without claiming unboundedness), extend the collision domain to multi-phase and
multi-separation probes, and resolve the A1 alignment orientation field if a
reflection quotient is ever declared.
