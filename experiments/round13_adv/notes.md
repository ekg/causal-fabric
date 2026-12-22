# Round-13 lane C1 (`closure-adv`) — independent adversarial replication and attack

**Status labels used:** `proved`, `independently reproduced`, `numerically supported`,
`conjectural`, `refuted`.  This lane is fresh-code adversarial replication of all
merged Round-13 lanes.  No target lane module is imported (AST-checked in
`core.ast_independence_audit`); target `experiments/round13_*/data/results.json`
files are parsed as opaque JSON data only, with their SHA-256 hashes recorded in
`data/results.json["target_sources"]`.  All arithmetic is exact integer /
Boolean / rational; there is no floating point, no random sampling and no
wall-clock dependence.

## 0. Reproduction and owned files

```bash
python3 -m experiments.round13_adv.run_all
python3 -m pytest -q tests/test_round13_adv.py
```

Owned files:

- `experiments/round13_adv/core.py` — fresh ECA/ring/bit/hash primitives, exact
  rational/GF(2) rank/nullity, pure-shift and full p-ring orbit enumeration,
  target provenance loader, AST independence audit.
- `experiments/round13_adv/witness.py` — direct Rule-110 ring-1120 witness
  certificate, fresh window phase segmentation, phase-sign/lookup/lift/gauge
  convention checks, phase ambiguity search, auxiliary charge witnesses.
- `experiments/round13_adv/reclass.py` — reconstruction and hash authentication
  of all 210 Round-11 unresolved entries, exact minimum-wall chain DP,
  classification and cap/radius sweep.
- `experiments/round13_adv/discovery.py` — full-ring two-domain segmentation,
  admissible boundary placement search, bias metrics, static bias witnesses,
  Rule-184 bound state, full p-ring orbit census for the 10-rule panel.
- `experiments/round13_adv/closure.py` — closure-chemistry data-only
  recomputation, closure-theory finite map/grammar/grammar-pumping/reproduction
  checkers, topological charge algebra, table charge systems, GF(2) invariants,
  width-mod-p refutation, phase-lock audit.
- `experiments/round13_adv/intrinsic.py` — orbit library, reflection and
  centre-only rules, shift-ether kinematics, overlap histogram, bubble
  annihilation, alternative backgrounds, common cyclic substring, template
  alias, decomposition ambiguity, segmentation-gauge checks.
- `experiments/round13_adv/sim.py` — collision and sustained multi-interface
  direct CA replication, onset diagnostics, recurrence certificate, cost
  arithmetic, negative controls and violation-witness conditions.
- `experiments/round13_adv/cyber.py` — reaction-network/core recompute,
  Rule-184 2-cell block transducer and exhaustive regulation search,
  self-modification, persistent glider/car induction+perturbation scans,
  Rule-30 negative control, Rule-90 duplication and Lucas certificate,
  reproduction obstructions.
- `experiments/round13_adv/reconcile.py` — bench track-closure recomputation,
  bench census/witness cross-check, unified panel class recomputation,
  cross-lane manifests/claims audit, hash-serialization audit.
- `experiments/round13_adv/run_all.py` — deterministic driver writing
  `data/results.json` and `manifest.json`.
- `experiments/round13_adv/notes.md`, `claims.tsv`, `tests/test_round13_adv.py`.

## 1. Adversarial method and check ledger

`run_all` executes 10 independent check sections and records each field-level
check as `{name, target, own, passed, note}`.  Overall counts are stored in
`data/results.json["checks_summary"]` and per section in `section_checks`.
The independent implementation deliberately differs from target code where the
declared problem allows it: bit-parallel CA updates, fresh window segmentation,
lexicographic min-wall DP tie-break, fresh Mealy/block transducer construction,
fresh CNF pumping and closure checkers, direct line simulations with interior
boundary margin, and an AST import audit.

## 2. Point 1 — reference-free formalism and the Rule-110 ring-1120 witness

- Independently enumerated Rule-110 pure-shift backgrounds `p<=14` from the
  rule alone: exactly 5 canonical orbits; maximal period is
  `w=00010011011111`, `p=14`, raw `s=10`, signed `s=-4`, `L=7`.
- Built the declared initial row (ether outside `[281,302)`, ether shifted by
  lookup `+6` inside) and evolved direct Rule-110 CA for `t=0..420`.
  Independent results **replicate** the target: piecewise formula
  `L_t=floor(281-t/2)`, `R_t=floor(302+2t/3)`, phase 0/8 with 0 mismatched
  rows/cells; defect counts at `t=0,84,168,252,336,420` are
  `11,67,123,179,235,291`; spans `19..509`; cyclic defect components `5..110`;
  metadata/defect/background hashes match under the declared serialization;
  reference-free window segmentation gives 2 cores `{0,8}` and 2 simple
  interfaces on all 421 rows; interface charges `{6,8}` sum to `0 mod 14`.
- **Alternative conventions:** phase-plus (`w[(i-s t+phi_plus)]`, interior
  `phi_plus=6`) produces byte-identical rows to phase-minus (`phi_minus=8`)
  at all 421 times; raw lookup `+6` equals phase-minus `-6=8 mod 14`.
  Charges under phase-plus are `{6,8}` in the opposite left/right order.
  Principal lift `(-7,7]` gives lifts `(-6,+6)` summing 0; raw representative
  lifts `6+8=14` do **not** sum to 0, so an integer lift is not a conserved
  quantity (winding is convention dependent).
- **Gauges:** global spatial translation and temporal-origin shift relabel all
  phases equally and leave the charge multiset `{6,8}` invariant.  Rule 110 is
  not left-right reflection symmetric (`f(001)=1 != f(100)=0`) and its ether
  is not rotation-equivalent to its reversal; reflection is correctly excluded.
- **Phase ambiguity:** for the one-bit row at site 300 our exhaustive local
  search finds **6** single-cell phase decompositions (phases `1,2,4,5,6,12`)
  plus interval variants, whereas `topo-charges` declared two alternatives
  (`phase-2 [300,302)` and `phase-8 [300,301)`).  This strengthens the
  non-identifiability claim rather than contradicting it.
- **Hash serialization discrepancy (qualified):** the same 1120-bit initial row
  hashes to `08ac3f...` in `refdom_formalism`/`closure_chemistry`/`cybernetics`
  (`sha256(bitword)`) and to `a343ca...` in `topo_charges`/`unified` (tagged
  hex-row format).  Both are self-consistent; hash strings are not directly
  comparable across lanes.  Additionally the `refdom_formalism` notes table
  lists signed `s=5` for the `p=8` orbit while its own `results.json` records
  `s_signed=-3`, the value consistent with its declared `(-p/2,p/2]` rule.

## 3. Point 2 — reclassification of the 210 unresolved Round-11 entries

Round-11 `experiments/round11_collisions/data/results.json` (SHA-256
`4cd1bf15...`) was parsed as data.  Unresolved entries: exactly 210 in the five
species pairs `(S05,S03),(S06,S03),(S07,S03),(S08,S03),(S08,S04)` (42 each).

- All 210 entries were reconstructed independently from species shapes,
  alignments, committed initial anchors and background cycle, then evolved
  direct Rule-110 around ring 980 to `T=220`.  All four committed hashes per
  entry match `210/210` (initial, final, spacetime, defect spacetime).
- Independent window segmentation (radius 7) and lexicographic exact
  minimum-wall DP under the outer-hull phase-0 gauge reproduce exactly:
  cause counts `{bare 0, single 90, multi 42, complex 77, no-core 1}`,
  cause-pair counts, wall-count distribution
  `3:5,4:72,5:19,6:16,7:16,8:5,9:20,10:15,11:17,12:16,13:6,14:3`,
  nonzero-core count distribution `0:1,1:90,2:60,3:59`, core phase-sequence
  distribution, interface-kind totals `simple 208 / third 362 / nonmonotone 27`,
  core-length robustness thresholds `1,4,7,14`, simple-interface counts, and
  `charge_sum ≡ 0 mod 14` for all 210 entries.
- **Qualified discrepancy — winding distribution:** target reports
  `0:114,1:60,-1:28,-2:5,2:2,-3:1`; with our lexicographically smallest minimum
  wall chain the distribution is `0:98,1:69,-1:31,-2:7,2:5`.  `W_min` and all
  classification counts are identical; winding depends on the unpublished
  tie-break between equal-wall phase sequences and on the lift convention.
  Only mod-14 charge balance is invariant.
- **Cap-relative classification:** sweeping declared caps gives explained
  counts `77` (wall cap 4), `132` (radius 7, wall cap 8), `115` (radius 14,
  wall cap 8), and `200` (wall cap 12).  The target's own nested count at wall
  cap 4 (`77`) matches; therefore `132/210` is a declared-cap statement, not an
  intrinsic complexity threshold.

## 4. Point 3 — multi-vacuum discovery, compressed representation, bias

- Independent cellwise two-domain segmentation of the witness over `t=0..428`
  yields 2 domains and 2 sharp interfaces on every row.  Admissible boundary
  placements at `t=0,84,...,420` are 1 for the left boundary and 4 for the
  right boundary (right cut slides 3 cells through template-overlap cells),
  matching `refdom_discovery`; canonical right boundaries are
  `300,356,412,468,524,580`.  Over all 429 rows the overlap-length histogram
  (`a_placements + b_placements - 2`) is `{1:36,2:72,3:107,4:107,5:71,6:36}`
  and the gap histogram is `{0:429}`, matching `intrinsic_id`.
- Reference-biased defect series/components replicate `refdom_discovery`
  (max defect count 292, max components 110, component excess 108); position
  list cost `707377 = 11*(421+sum(|D_t|))` and raw cost `471520` reproduce.
  Declared graph/trajectory cost arithmetic (`84+15577=15661`,
  `84+9+67+55=215`) is consistent; these are declared encodings, not lower
  bounds.
- Removing phase `psi=8` turns the alternate domain into an unresolved gap of
  length `19` at `t=0` and `509` at `t=420`, exactly the canonical interior
  extent.
- Static bias witnesses replicate exactly: Rule-184 all-zero vs alternating
  `01` reference (28 defects/28 components per row; bitmap 952, position list
  2958), Rule-90 `011` vs zero reference (8 defects/4 components; bitmap 204,
  position list 612).  Rule-184 single-particle bound state replicates (2
  domains, 2 interfaces, inner length 1, velocity `1/1`).
- Fresh full p-ring functional-graph cycle census matches the 10-rule panel
  exactly: `110:20, 54:35, 184:353, 30:23, 45:41, 22:19, 90:86, 0:1, 255:1, 8:1`
  orbits with matching fixed-point / shift-ether / general-cycle splits.

## 5. Point 4 — closure/chemistry, hierarchy, charge, intrinsic identifiability

**Closure-chemistry data recomputation** (from committed `closure_chemistry`
JSON as data): 1757 experiments = 1258 resolved + 499 unresolved/foreign;
outcome classes `domain_interface 832, unresolved 499, emergent_known 408,
annihilation 13, composite_bound 4, emergent_new 1`; 44 species = 33 interfaces
+ 11 molecules, 19 elementary + 25 composite; 131 productive rules, grammar
size 150; round new species `[13,11,1]`, widths `[20,27,18]`, round 3
cap-truncated at 900/1047; resolved charge failures 0/1258; unresolved charge
failures 133/499; 4 self-constructing witnesses with 2 unique signatures; per
round three-body novel witnesses `[3,1,0]` total 4.  All match.

**Closure-theory checkers** (fresh implementations): n=2 all 256 maps give 9
monotone-extensive maps, 36 orbit checks, 0 bound failures, 1 monotone
non-extensive cycle map; n=3 all 4096 extensive maps give 216 monotone maps,
1728 orbit checks, 0 failures; all 19683 single-valued n=3 grammars (157464
orbits) obey the `n-|P0|` bound; our own n=4 seeded sample obeys the bound
(max 3 rounds); chain tightness 3 and 7; doubling schema counts/widths
`1,2,4,8,16,32,64`; truncated width-2 fixed point `{1,11}` not globally closed;
quotient chain rounds `1,3,7,13`; Z14 addition stabilizes in 4 rounds;
reversal is not a congruence; all 64 concatenation-generator subsets pass the
finiteness criterion; all 1024 two-nonterminal CNF grammars split
550 infinite / 474 finite with 0 mismatches; nonunique factorization and cost
non-additivity; GF(2) linearity of Rules 90/102/170 and non-linearity of
54/110/184; Rule-184 particle-number conservation (510 ring states, local
identity, 126 open-line states); ECA single-cell duplication exactly 16 rules;
mass obstruction (8192 subset networks, 0 violations), multiplicity
obstruction (191 networks), bounded mass 22 multisets.  All match.

**Charge/table/microscopic claims:** exhaustive closed-loop telescoping for
`p in {2,3,4,5,7,14}` has 0 failures; gauge checks pass; phase quotient orders
for Rule 110 (14), Rule 184 (2), Rule-54 pure shift (4) match, while the Rule-54
general-cycle order 8 depends on the declared `H={(0,0),(2,2)}`.  Re-derived
table charge systems from Round-11 entries give Rule 110: 353 entries, 10
species, rational rank 7 / nullity 3; Rule 54: 16 entries, 4 species, rank 3 /
nullity 1; width-mod-p refuted with `334/353` (Rule 110) and `8/16` (Rule 54)
failures; Rule-184 alternating bridge 5 entries 0 violations.  GF(2) raw-spin
nullities replicate: Rule 184 all 1; Rule 54 `0` except `n=4` nullity 2; Rule
110 all 0.  Same orbit species are all phase-locked for Rule 110, and only
`R54-S02,R54-N01` for Rule 54.  Total ones not conserved witnesses
`1000->1001` (Rule 110) and `1000->1101` (Rule 54)
replicate.

**Qualified limitation:** the declared Q-valued additive-density dimensions
`k=1..6` (target: Rule 184 all 1; Rules 54/110 all 0) are not reproduced by a
naive ring-constraint matrix because that matrix includes zero-sum coboundary
densities (k=1 matches, k>=2 dimensions inflate).  We independently verified
only k=1 and the GF(2), bridge, table and obstruction claims; the
coboundary-quotient/de-Bruijn computation remains an open risk in this lane.

**Intrinsic identifiability:** orbit library counts match for Rules 110/54/184/30
(`12/25/353/7` orbits; `5/6/353/5` pure-shift) and unique canonical cycle word
counts (`38/72/353/11`); reflection symmetric set and reflected rules match;
centre-only rules are exactly `{0,51,204,255}`; shift-ether canonical interior
lengths `[19,117,509]` and interface charges `{6,8}`, overlap histogram and
boundary recurrences `(q,d)=(4,-2)` left and `(3,2)` right match; the
annihilating shifted bubble reproduces the diff sequence
`[14,14,12,13,12,10,10,11,8,8,8,7,6,6,4,5,4,2,2,3,0]`; alternative-background
witnesses reproduce (`r110_glider_a` ether max defect 5 vs zero 163;
`r184_car` zero 1 vs all-one 23); common cyclic substring maxima
`12,13,13,7` match; Rule-184 N=8 initial `101` is simultaneously one width-3
composite template and two width-1 cars (both exact for 5 steps); truncated
p13/p14 one-1 templates match the 24-ring car row on 24/24 sites; window radii
3 and 7 preserve charges while changing gap lengths, and radius 1 (2-cell
window) over-segments (identifiability limit).

## 6. Point 5 — domain simulator, cybernetics and constructions/obstructions

- **Collision witness:** initial row built from declared `[281,330)` phase-8
  domain reproduces the committed initial-row hash; direct evolution to
  `t=2000` reproduces the committed direct-row hash; direct canonical
  phase-0 interval first reaches length `14` at exactly `t=905` with interval
  `(932,946)`, matching the simulator onset state (cut alignment residues both
  `y=2`; displacements consistent with velocities `2/3` from pos 328 and
  `-1/2` from pos 281 up to schedule lag).  Direct rows for `t<905` are exact
  two-domain rows; row `t=917` and `t=2000` equal uniform phase-8; all five
  tail spot hashes (`2001..100000`) match; cost arithmetic `N*T` and
  `N*T_verify` matches; `cut_advances=1834=2*917`.
- **Sustained multi-interface:** initial row hash matches; direct rows to
  `t=2000` match committed direct and predicted hashes; recurrence
  `X_{t+4}=shift_{-2} X_t` has 0 failures at `t=0..3` and propagates the whole
  prefix; all four deep spot hashes (`3000,10000,50000,100000`) match; seven
  charge-8 interfaces give balance lifts `-42`, sum `56 ≡ 0 mod 14`.
- **Negative controls/violations:** flipping cell 575 breaks the recurrence;
  seven declarative failure codes are consistent with their minimal
  conditions (`ring_alias` 1121 not divisible by 14, `domain_too_small`
  14<42, endpoint mismatch `8 != 2`, etc.); uniform vacuum has 0 interfaces and
  0 events.
- **Cybernetics:** reaction network recomputed exactly from `closure_chemistry`
  records: 256 distinct multiset rules, 246 distinct incoming multisets, 10
  ambiguous incoming multisets, 42 catalytic reactions, 4 autocatalytic, 40
  catalytic synthesis, 412 coarse template-class transitions, resolved charge
  failures 0/1258, unresolved 133/499; greatest self-sustaining core is 21
  species (20 interfaces + 1 molecule), 108 core rules, 0 leaks, 7 pruning
  passes, 6 elementary never produced.  The 2-cell Rule-184 block machine
  reproduces all constant-input trajectories; zero input has witness `2->0`;
  both input ports are step-1 sensors; both output ports are state-controlled;
  exhaustive regulation search gives `32` word policies and `2` each for
  parity/left-bit/right-bit, with constant open-loop `u=1` also valid and `u=0`
  failing.  Self-modification machine reproduces the all-ones trajectory
  `0,0,0,1,1,1,1`, switch step 3, input-independent timing for all 32
  length-5 input words, and 0 fixed-program switches.  Persistent modes:
  Rule-110 glider closed form holds on ring 1120 for 31 block times
  (34,720 cell comparisons, 0 failures; target checked a 600-cell window);
  Rule-184 car holds for 61 block times over ring 160 (9,760 comparisons, 0
  failures); all 8 Rule-110 and 7 Rule-184 single-bit perturbation scans
  reproduce target final count/span/max-span exactly when using the same
  zero-padded finite window with an interior boundary margin equal to the
  horizon; Rule-30 spans are exactly `2t+1` with zero rigid `(q,d)` candidates
  for `q<=6,|d|<=6`.
  Rule-90 duplication scan gives exactly 16 rules including 90; Lucas closed
  form matches direct CA for 33 steps on a 90-window with 0 mismatches;
  Rule-184 open-line loss identity holds on 126 states.
- **Qualified:** the canonical Round-9 feedthrough/delay2/latch transducer
  controls were read as committed data rather than rebuilt from independent
  machine definitions; their declared properties are consistent but not
  independently re-derived.

## 7. Cross-lane audit

- AST audit confirms no file in this lane imports any target Round-13 lane
  module.  All 10 target manifests exist and their `results_sha256` match the
  committed `data/results.json` bytes; source-hash mismatches and missing
  source files: 0.  All 10 target `claims.tsv` files have the exact 9-column
  header, `round=13`, and allowed statuses (146 claim rows total).
- Bench track-closure recomputation from committed `base_edges` matches all 9
  rules' history sizes, closure sizes and new-species per round
  (`110:[14,36]`, `54:[24,69,105,121]`, `184:[91,246,256]`, ...).
  Bench pure-shift/fixed-point census counts and witness defect/charge/velocity
  fields match.
- Unified panel classification recomputed from closure-chemistry fields
  matches all 12 rules; class counts are `vacuous 7`,
  `ballistic_no_products 3`, `weak_fixed_point 1`, `open_combinatorial 1`.
  Unified ring-1120 certificate and criteria/background comparison counts match.
- **Hash-format caveat:** witness hash strings differ across lanes by declared
  serialization (see §2); cross-lane comparisons must compare canonical row
  contents, not hash strings.

## 8. Limitations, open risks and next step

- All evidence is exact but bounded by the declared caps (witness `T=420`,
  reclassification `T=220`, panel `p<=14`, CNF caps 8/12/14, GF(2) rings
  `n<=12`, simulator horizons `10^5` with direct verification to `2000`,
  perturbation horizons 60, etc.); no asymptotic or unbounded claim is made.
- Open risks: (i) winding-phase-sequence distribution depends on an
  unpublished tie-break; (ii) reclassification explained count is cap-relative;
  (iii) Q-valued additive densities for support `k>=2` were not independently
  recomputed modulo coboundaries; (iv) canonical Round-9 transducer controls
  were not rebuilt from independent machine definitions; (v) hash strings are
  lane-local serializations.
- The adversarial verdict is **replicated with qualified caveats**: no central
  target claim was refuted, and all check items pass (0 failures).  The
  qualified items above are documented as witness-bearing discrepancies.

**Next step:** an independent coboundary-quotient additive-density computation
and a reconstruction of the canonical Round-9 transducer control machines from
their definitions would close the remaining qualified gaps; re-running the
reclassification with an explicitly published tie-break rule would make the
winding distribution reproducible.
