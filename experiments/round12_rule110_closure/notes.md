# Round-12 lane A2 (`rule110-closure`): bounded iterated closure on Rule 110

Owner: `round12-rule110-closure`. Owned paths:
`experiments/round12_rule110_closure/` and `tests/test_round12_rule110_closure.py`.

Reproduce (from the repository root):

```bash
python3 -m experiments.round12_rule110_closure.run_all   # ~63 s, writes data/results.json + manifest.json
python3 -m pytest -q tests/test_round12_rule110_closure.py
```

All arithmetic is exact integer / boolean / rational (`fractions.Fraction`)
arithmetic with SHA-256 over deterministic ASCII JSON; no floating point and
no wall-clock dependence.  Every result below is **exact within the declared
finite caps** recorded in `data/results.json["caps"]` and
`manifest.json["parameters"]`.  Finite-round observations do not prove
unbounded hierarchy, asymptotic non-closure or asymptotic completeness.

## 1. Conventions (carried from project context / ROUND12_BRIEF)

- **ECA rule:** `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`.
- **Ring:** cell `i` is bit `i` of an integer, cell `0` leftmost; synchronous
  radius-one update with indices modulo `N`; `shift_s(w)[i] = w[(i - s) mod p]`
  moves patterns right for `s > 0`.
- **Background / ether:** minimal temporal cycle of minimal spatial period
  `p` words; a pure-shift background satisfies `F_R(B_t) = shift_s(B_t)` with
  `L = p / gcd(p, s)` (`L = 1` if `s = 0`) and is canonical under uniform
  spatial rotation and temporal-origin rotation.
- **Defect / species:** `D_t = X_t XOR B_t`; a rigid localized species has
  minimal temporal period `q`, integer displacement `d`, normalized support
  shape cycle and anchor steps with `sum(steps) = d`; minimal periodic window
  width is `max_phase span(shape_phase)`.
- **Species equivalence / canonical ID:** quotient spatial translation
  (anchor), temporal phase shift and background-orbit phase/spatial rotation;
  reflection is **not** quotiented on Rule 110 (`reflected_rule(110) = 124`).
  Canonical payload and ID `R{rule}-{sha256(canonical_payload)[:12]}` are
  identical to lane A1 `closure-model`; verified 23/23 against lane A1's
  committed mapping table.
- **Alignments:** a species placement `(phase, anchor_residue mod p)` is valid
  iff starting from that shape on `B_0` reproduces the whole species cycle
  exactly for the declared alignment horizon `max(2q + 2L + 10, 30)` on a ring
  of `max(16p, 160)` cells (rounded up to a multiple of `p`).  This is a
  bounded exact placement certificate; it reproduces all 11 committed
  Round-11 Rule-110 alignment sets exactly.
- **Reaction keys:** arity-2 keys are
  `(ordered species pair, left/right phase and anchor residue, separation
  scale in multiples of p, horizon)`.  Arity-3 probes are declared
  deterministically: unordered species triples with three distinct reduced
  velocities, ordered internally by decreasing velocity (tie-break canonical
  ID), each participant at its lexicographically first valid alignment,
  consecutive separation scales `[0, 0]`, horizon `T`; at most 6 probes
  (sorted by participant ID tuple).
- **Outcome classes:** `annihilation`, `non_colliding`, `resolved_known`,
  `emergent_resolved` with subkind `known` or `new`, `unresolved`, `foreign`
  (cap escape with an exact witness).  `unresolved` and `foreign` rows are
  excluded from conservation equations and counted explicitly.
- **Closure operator `Phi`:** synchronous.  Keys are generated from the
  species set at the start of the round; every key is evaluated exactly; new
  persistent products (with a rigid-cycle certificate) are added to `S`; their
  alignments are computed by the exact placement test; the conservation
  nullspace over resolved rows is recomputed; first-discovery provenance edges
  are recorded.  New species enter the declared collision domain at the next
  application.
- **Per-round recorded data:** each round history entry records the species set
  after the round (`species_set_after`: canonical ID, q, d, width, reduced
  velocity, new/existing status), detailed `new_species` (canonical shape and
  anchor-step cycles, ether-frame coordinates), new-species provenance,
  collision counts by outcome class and emergent subkind, declared arity-3
  probes and their outcomes, conservation rank/nullity, cumulative cost
  (collision keys, arity-3 probes, new species, species-set size), and round
  hashes (`state_hash`, `projection_hash`, `reaction_table_sha256`).
- **Closure modalities within caps:** `strong_closure` (full domain coverage,
  all outcomes resolved in `S`, no unresolved/foreign/uncatalogued rows),
  `weak_closure`/`round_fixed_point` (`Phi(L) = L` in the stabilized
  projection), `hierarchy` (at least two consecutive growth rounds with
  strictly increasing maximum new-species width; bounded evidence only),
  `non_closure` (any foreign cap escape or declared-domain cap escape),
  `vacuous` (no persistent localized species in caps).  Precedence:
  `vacuous > non_closure > hierarchy > strong_closure > weak_closure >
  undetermined_within_caps`.

## 2. Exact algorithms and certificates

1. **Ether enumeration from the rule alone.** Enumerate all `p`-bit words with
   `p <= p_max = 14` (32766 words, 32476 primitive), compute the exact ring
   update, and test whether it equals a cyclic shift `shift_s(w)` for some
   `s in 0..p-1` (36 hits, 5 distinct pure-shift orbits after canonicalization
   and dedup).  Selection (declared): maximal `p`, then maximal `L`, then
   lexicographically smallest canonical word cycle.  Result:
   `w = 00010011011111`, `p = 14`, `L = 7`, raw `s = 10`, signed `s = -4`
   (agrees with ROUND12_BRIEF and Round-11).
2. **Rigid-cycle certificate.** `find_rigid_cycle` scans `t0` up to
   declaration, `q` ascending, and requires exact `D_{t+q} = shift_e(D_t)` for
   every row in `[t0, V-q]`, non-empty interior support of span `<= span_max`,
   constant defect cell count and `|e| <= q` (radius-one causal bound).  The
   certificate records `t0, q, e`, number of rigidity checks and caps.
3. **Collision evaluator.** Two (or three) declared species are placed
   residue-congruently on the shared pure-shift background ring at declared
   separations; the initial excitation is `X_0 = B_0 XOR D_1 XOR ...`; exact
   ring evolution to horizon `T`; independent free trajectories determine the
   first interaction onset; outgoing known species are matched by exact
   template equality inside windows expanded by `verification_margin` plus
   `backward_verify_steps` backward exact checks; the residual background-frame
   defect rows are searched for a rigid cycle.  A rigid residual exceeding
   `q_max` or `width_max` is classified `foreign` with an exact escape witness;
   a non-empty non-rigid residual within caps is `unresolved`.
4. **Conservation nullspace.** Exact rational RREF of count equations
   `count_out - count_in = 0` over resolved rows whose species are all in the
   declared species set; every basis vector is verified against every row.
   This is proved only **relative to the declared resolved subtable**; no
   microscopic or physical conservation claim is made.
5. **Determinism / invariance checks.** Canonicalization idempotence for every
   species seen; spatial translation invariance; temporal phase-rotation
   invariance; background-orbit rotation invariance; reflection non-symmetry
   and rejection of a reflection quotient on Rule 110; collision-free ID
   registry at prefix 12.  All 7 checks pass.

## 3. Exact results

### 3.1 Rule-derived ether and initial species (no hardcoded shapes)

- Ether enumeration: 32766 words, 32476 primitive, 36 pure-shift hits, 5
  distinct pure-shift orbits; selected `p=14, L=7, s_raw=10, s_signed=-4`,
  `word=00010011011111`, background orbit SHA-256
  `0979692bc76dc32fcb13dfd7e8e1fa7541f1f131baa5368f0804dcd524ac86bc`.
- Exhaustive small-seed scan (`caps.seed_small`: ring_periods 20,
  seed_len_max 6, horizon 80, q_max 8, min_checks 20, span_max 40, t0_max 15):
  1680 seeds tested, 37 accepted, **6 species**.
- Deterministic LCG wide-seed scan (`caps.seed_wide`: 4096 trials, seed 777,
  stride 1, max seed length 24, bits seed 1000, ring_periods 32, horizon 120,
  q_max 30, min_checks 20, span_max 50, t0_max 20): 3932 seeds tested (some
  were background-equal), 93 accepted, 33 distinct species.  After the
  declared filter (keep small-stage species; for each previously unseen
  reduced velocity keep the deterministic minimum-width candidate) the initial
  set has **8 species**: `R110-d0db176d2662` (q3,d2,w7 = Round-11 R110-S05 /
  catalogue S01), `R110-7cccf562ce63` (q3,d2,w12 = R110-S06),
  `R110-9bcc085feef8` (q3,d2,w12 = R110-S07), `R110-fda1782b46e8` (q3,d2,w16
  = R110-S08), `R110-36c51d6909ef` (q7,d0,w14 = R110-S03),
  `R110-174fa8851bba` (q7,d0,w14 = R110-S04), `R110-792fdc74cbde`
  (q4,d-2,w27 = R110-S01), `R110-3b48b3036369` (q30,d-8,w31 = R110-S02).
- Round-11 reconciliation: 11 Rule-110 collision species + 12 catalogue rows
  canonicalized; 8/8 committed seed witnesses replayed with a derived rigid
  cycle and matching canonical ID; rigidity check failures 0; alignments
  11/11 equal to committed; cross-lane agreement with A1's mapping table 23/23;
  catalogue mismatch witnesses reproduced (`catalogue S01 = collision
  R110-S05`; q4,d-2 and q30,d-8 species absent from the Round-11 catalogue).
  Source file hashes are recorded in `data/results.json["round11_reconciliation"]["source_files"]`.

### 3.2 Exact independent reproduction of Round-11 collision table and conservation

- Evaluating the 544 Round-11 committed Rule-110 pair keys with this lane's
  direct evaluator (7-species table seed, same declared caps: ring_periods 70,
  horizon 220, separation scales [0,1], margins 14, residual window 90 /
  q_max 30 / span_max 80 / min_checks 15) reproduces **544/544** outcome kinds,
  outgoing known multisets and emergent canonical species IDs exactly:
  96 annihilation, 238 emergent_resolved, 210 unresolved, 0 mismatches.
- Round-1 conservation basis on the 7-species table seed + 3 emergent products
  (10 variables, 334 resolved collision equations) is exactly rank 7 /
  nullity 3.  The rational basis spans the committed Round-11 basis subspace
  (rank ours 3 = rank committed 3 = combined 3; committed 353 equations = 334
  collision rows + 19 negative controls).

### 3.3 Primary closure run: all 8 rule-derived seed species

Caps (shared, `caps` in results): pair_domain `approaching_only`,
separation_scales `[0,1]`, horizon 220, ring_periods 70, initial/verification
margin 14, backward_verify_steps 6, residual_window 90, residual_q_max 30,
residual_min_checks 15, residual_span_max 80, q_max 32, width_max 40,
max_keys 16000, max_rounds 3, arity3 policy 6 distinct-velocity triples.

| round | species | keys (pair+3-body) | annihilation | emergent NEW (known) | resolved_known | non_colliding | unresolved | foreign | conservation eq/rank/nullity | new-species widths | state hash (prefix) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 8 -> 15 | 2350 (2344+6) | 192 | 579 (0) | 60 | 0 | 1346 (673/1175) | 173 | 831/15/0 | 20,31,34,34,36,37,38 | 25dffdc30bdec38f |
| 2 | 15 -> 30 | 15798 (15792+6) | 412 | 1332 (0) | 1962 | 2 | 11653 (73.8%) | 437 | 3708/30/0 | 16,17,24,...,37,39 | 66abf024e8a9ed95 |
| 3 | 30 (pre-round) | domain size 68790 > max_keys 16000 | - | - | - | - | - | - | - | - | cap escape |

- Round-1 declared arity-3 probes: 6/6 unresolved.  Round-2: 3 resolved_known,
  3 unresolved; no arity-3 probe created a new species.  All new species came
  from pair collisions.
- Round-1 new species: `R110-19f59f8ec126` (q30,d-8,w38 = Round-11 N01),
  `R110-590cfe045843` (q4,d-2,w37 = N02), `R110-3d4e233537d7` (q7,d0,w20 =
  N03), plus `R110-4081f47491ed` (q30,d-8,w34), `R110-80b407c795f7`
  (q30,d-8,w31), `R110-859784583cde` (q30,d-8,w34), `R110-ea53092661f6`
  (q30,d-8,w36).  Round-2 new species include `R110-5a26e0fe5056` (q3,d2,w16),
  `R110-4d74defffce8` (q4,d-2,w37), `R110-1866facc34b4` (q7,d0,w24),
  `R110-f2375d9e41e8` (q7,d0,w17), `R110-fb09d4d07c02` (q7,d0,w27),
  `R110-f53364335a50` (q4,d-2,w31), `R110-919372330901` (q30,d-8,w39) and
  nine other q30 species of widths 31-37.
- Ether-frame coordinates: every observed species has `d - s*q ≡ 0 (mod 14)`
  (raw `d - 10q`: -28 for q3,d2; -42 for q4,d-2; -70 for q7,d0; -308 for
  q30,d-8), consistent with the Round-11 ether-frame residues; lab reduced
  velocities are `2/3`, `-1/2`, `0/1`, `-4/15`.
- **Status:** `primary = non_closure` (strong_closure false, weak_closure
  false, domain_cap_escape true, hierarchy flag true as bounded evidence:
  max new-species width 38 -> 39 in consecutive growth rounds, species set
  8 -> 15 -> 30).  `hierarchy=true` is explicitly bounded evidence only; it is
  not an unbounded-hierarchy claim.
- **Obstruction witnesses (exact, within caps):**
  - Foreign cap escapes: 610 across rounds (173 + 437), all exceeding
    `width_max = 40` (width range 41..75; q in {30, 4, 7}; no product exceeded
    `q_max = 32`).  Example: collision of `R110-174fa8851bba` (q7,d0,w14) with
    `R110-3b48b3036369` (q30,d-8,w31) at `(phase 0, anchor 0)` +
    `(phase 13, anchor 2)`, scale 0, horizon 220 produces a rigid product
    `R110-88c6f7f40b7b` (q30,d-8,width 59 > 40); witness recorded in
    `results["primary_closure_run"]["history"][0]["escape_witnesses"]`.
  - Unresolved growing residuals: round 2 has 11653 unresolved rows (73.8%);
    2786 have residual span at `T = 220` above `residual_span_max = 80`; 7249
    have a non-settling last-window cell-count growth; max residual cells 97,
    max span 214.  Example: pair `(R110-174fa8851bba, R110-3b48b3036369)` at
    `(phase 0, anchor 0)` + `(phase 17, anchor 0)`, scale 0: residual
    `cells_at_T = 43`, `span_at_T = 87`, last-window sizes
    `[36,40,44,38,41,40,43,35,41,43]`; recorded in
    `results["primary_closure_run"]["status"]["unresolved_summary"]`.
  - Declared-domain cap escape at round 3: regenerated domain size 68790 >
    `max_keys = 16000` from 30 species; exact witness in
    `status["domain_escape_witness"]`.

### 3.4 Secondary run: Round-11 table subset (7 species, excluding q30 seed)

This ablation isolates the effect of the wide q=30 seed species omitted from
Round-11's table cap.

| round | species | keys | annihilation | emergent NEW | resolved_known | unresolved | foreign | conservation eq/rank/nullity | new-species widths |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 7 -> 10 | 550 (544+6) | 96 | 238 | 0 | 216 (108/275) | 0 | 334/7/3 | 20,37,38 |
| 2 | 10 -> 21 | 3498 (3492+6) | 252 | 758 | 268 | 2104 (60.1%) | 116 | 1278/21/0 | 24,...,37 |
| 3 | 21 (pre-round) | domain size 34598 > max_keys 16000 | - | - | - | - | - | - | cap escape |

Round 1 adds exactly the 3 Round-11 emergent species (N01, N02, N03) and no
foreign outcomes; round 2 adds 11 new species, including
`R110-3b48b3036369` (q30,d-8,w31, canonical ID = Round-11 R110-S02 which was
absent from the Round-11 table), first produced by the newly discovered pair
N03 (`R110-3d4e233537d7`) + N01 (`R110-19f59f8ec126`).  Round-2 arity-3
probes: 6/6 unresolved.  Foreign escapes: 116, widths 41..45 > 40.
Unresolved round 2: 2104 (580 with span > 80; max cells 92, max span 156).
Status: `non_closure` (domain_cap_escape true); `hierarchy=false` under the
declared strict max-width criterion (38 -> 37), with a bounded increasing
q-class width witness q7: 20 -> 24 -> 27 across rounds.

### 3.5 Negative controls and aliasing / re-ID

- Bounded scan controls (`caps.control_scan`: ring_periods 40, seed_len_max 2,
  horizon 12, q_max 4, min_checks 4, span_max 4, t0_max 2):
  - Rule 0 (background `0`): 4 seeds, 0 species -> vacuous.
  - Rule 255 (background `1`): 4 seeds, 0 species -> vacuous.
  - Rule 30 (selected pure-shift background `01`, p=2, L=1): 8 seeds, 0
    species -> vacuous.
  - Rule 90 (background `0`): 12 seeds, 0 species -> vacuous.
  - Rule 184 positive control (zero background): 4 seeds, 2 species
    (`R184-9df527b92e6d`, q1,d1,w1 = Round-11 R184Z-S01 canonical ID;
    `R184-e3ca51677752`, q1,d1,w3), non-vacuous.
- Aliasing / re-ID checks (7/7 pass): recanonicalization idempotence for all
  species seen; spatial-translation invariance; temporal phase-rotation
  invariance; background-orbit rotation invariance; `reflected_rule(110)=124`
  and reflection quotient rejected; collision-free canonical-ID registry
  (prefix 12) over all species seen.
- Determinism: two independent `Phi` applications on the 7-species state have
  identical state hashes; round hashes (`state_hash`, `projection_hash`,
  `reaction_table_sha256`) are recorded per round.

## 4. What is proved, what is only bounded evidence

Proved (exact finite computation / rational algebra within the declared caps):

- Rule-derived ether census/selection for `p <= 14` and initial 8-species
  discovery for the declared seed caps; Round-11 witness replays and canonical
  ID reconciliation (23/23 vs lane A1).
- Exact reproduction of the 544-entry Round-11 Rule-110 collision table
  (outcome kinds, outgoing multisets, emergent canonical IDs) and of the
  Round-11 count-conservation basis subspace (rank 7 / nullity 3).
- Within `caps`: `Phi` on the 8-species rule-derived set is **not closed**
  (`non_closure`): exact foreign cap-escape witnesses (width 41..75 > 40) in
  rounds 1 and 2, 11653 unresolved rows in round 2 (73.8%, 2786 with residual
  span > 80, 7249 with growing last-window sizes), and a declared-domain cap
  escape at round 3 (68790 > 16000).  Round-1/round-2 conservation nullity
  collapses to 0 (rank equals variable count) once closure-generated species
  populate the resolved subtable.
- Negative-control vacuity for rules 0/255/30/90 and non-vacuity for Rule 184
  within the declared control caps; canonicalization invariance and reflection
  non-symmetry for Rule 110; collision-free canonical IDs.

Bounded evidence only / not established:

- The bounded `hierarchy` flag (two consecutive growth rounds with max new
  width 38 -> 39 in the primary run) is finite-round evidence; it does **not**
  prove an unbounded composite hierarchy.  Likewise `non_closure` is proved
  only relative to the declared caps (`width_max=40`, `max_keys=16000`,
  residual caps, horizon 220); products wider than 40 are classified `foreign`
  but were not added or iterated further.
- `unresolved` rows are only non-rigid within the declared residual window 90,
  `q_max=30`, `span_max=80` at horizon 220; they may resolve at larger
  horizons/caps.
- Table-relative count conservation (and its collapse to nullity 0) is not a
  microscopic conservation theorem and does not cover unresolved/foreign rows.
- Whether Rule 110 admits any finite bounded-width closure at all, or fails to
  close asymptotically, remains open/conjectural; no unbounded claim is made.

## 5. Limitations and next step

Limitations: finite ring sizes and periodic pure-shift background only; fixed
horizon 220; collision domain restricted to approaching velocity pairs plus 6
declared arity-3 probes; separation scales [0,1]; initial species filtered to
one minimum-width candidate per unseen reduced velocity; `width_max=40` and
`max_keys=16000` intentionally create cap escapes that are reported as
obstructions rather than resolved.

Next step: feed the exact foreign/unresolved/domain-escape witnesses to
Round-12 Stage B lanes — resolve unbounded hierarchy conditions via an
invariant or width-growth lower bound (`hierarchy-growth`/`cybernetic-criterion`),
test microscopic conservation bridges on the closure-generated species
(`conservation-bridge`), and search for a sustained periodic collision schedule
among the resolved reactions (`sustained-long-horizon`).
