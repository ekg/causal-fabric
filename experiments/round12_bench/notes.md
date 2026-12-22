# Round-12 lane `bench` — deterministic exact closure benchmark

Owner: `round12-bench`. Round: `12`.
Files: `experiments/round12_bench/`, `tests/test_round12_bench.py`.

Every number in `data/results.json` is produced by exact Boolean / integer /
rational (`fractions.Fraction`) enumeration and deterministic ordered loops.
**No floating point is used anywhere in this lane.** All results are finite and
bounded by the caps recorded in `results.json["caps"]`; they are bounded
supporting evidence only and never establish asymptotic, completeness,
unbounded-hierarchy, physical or continuum claims.

Reproduce from the repository root:

```bash
python3 -m experiments.round12_bench.run_all
python3 -m pytest -q tests/test_round12_bench.py
python3 tools/verify_manifests.py
```

---

## 1. Conventions and exact objects (`proved`, definitional)

* **ECA rule:** `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`.
* **Ring:** cell `i` is bit `i`, cell `0` leftmost, neighbours
  `i-1, i+1 mod N`; `shift_s(w)[i] = w[(i-s) mod n]` moves a pattern right for
  `s > 0`. Ring widths are multiples of the background period.
* **Pure-shift background:** minimal-period word `w` with
  `F_R(w) = shift_s(w)`; temporal period `L = p/gcd(p,s)` (`L = 1` if `s = 0`)
  and phase formula `F_R^t(w)[i] = w[(i - s*t) mod p]`. Background orbits are
  canonicalized by lexicographically minimal spatial rotation; `s` is invariant
  under rotation. Block-shift backgrounds are outside this bench.
* **Defect and comoving species frame:** `D_t = X_t XOR B_t` and
  `E_t = shift_{-s*t}(D_t)`. Under a temporal shift by `k` (with the background
  orbit phase carried along), `E` shifts by pure time translation; spatial
  translations by multiples of `p` leave `E` invariant while translations by a
  non-multiple of `p` change the local background word and are **not**
  identified. Reflection is recorded per rule (`rule_reflection_symmetric`) but
  is excluded from canonicalization for every rule (`canonicalization_includes_reflection = false`).
* **Canonical species:** a periodic localized defect trajectory is extracted as
  `(t0, q, d)` with minimal `q` such that `D_{t+q} = shift_d(D_t)` and exact
  localization span `<= span_max`. Its comoving local state is
  `(anchor_residue_mod_p, normalized_shape)` per phase. Since after `q` steps
  the residue advances by `d_ether = d - s*q`, the canonical cycle uses the
  extended period `q_ext = q * (p / gcd(p, d_ether mod p))` (synthesized from
  the `q` observed phases and `d_ether`), and canonicalizes over cyclic
  rotations of this extended cycle. Canonical IDs are
  `R{rule}-{sha256(canonical_key)[:12]}`; the canonical key records
  `(rule, background word, p, q, q_ext, d, ether_residue_mod_p, canonical cycle)`.
* **Language state and `Phi`:** for one rule,
  `L = (rule, primary background, species set S, collision table R,
  conservation basis C, caps, provenance)`. One application of `Phi`
  recomputes all unordered pair probes of `S`:
  - place both species at aligned background-phase residues, separated by a
    declared arc multiple of `p`, on a large ring;
  - simulate each species alone and their XOR superposition; exact interaction
    is the first violation of `X_probe(t) = X_A(t) XOR X_B(t) XOR B_t`;
  - if the superposition holds for the whole horizon: `free_passthrough`;
  - otherwise classify tail components against all known species by exact
    normalized shape and anchor-displacement sequences over a declared tail:
    `annihilation`, `emergent_resolved` (known products), `emergent_new`
    (single unknown localized product certified by exact periodicity),
    `unresolved` (varying/ambiguous/unmatched), or `foreign` (localized product
    outside the declared width/period caps);
  - add accepted new canonical species to `S` for the next round, recompute the
    collision table for the enlarged set, and recompute the exact rational
    nullspace of the resolved reaction stoichiometry matrix.
* **Closure modalities (bench labels, bounded):**
  - `strong_closure`: fixed point reached (no new species in the last round) and
    every declared pair resolved with no unresolved/foreign outcomes.
  - `weak_closure`: fixed point reached with unresolved outcomes remaining.
  - `hierarchy_bounded`: still producing new canonical species at `max_rounds`.
  - `non_closure_bounded`: a `foreign` outcome or species-cap escape within caps.
  - `vacuous`: no persistent localized species discovered under caps.

---

## 2. Declared caps (`core.CAPS`)

Panel `[110, 54, 184, 30, 45, 22, 90, 0, 255]`.

* background census `p_max = 14`;
* initial discovery: scan at most `backgrounds_scan_max = 8` background orbits
  (in canonical `(p, word)` order); `ring_width_min = 96`; `horizon = 28`;
  `seed_len_max = 4`; all background phase placements `0..p-1`; `q_max = 8`;
  `d_max = 4`; `span_max = 14`; `min_rigid_checks = 8`;
* closure: `max_rounds = 3`; `max_species = 8`;
* collision probes: `collision_horizon = 64`; `collision_ring_width_min = 256`;
  `collision_separation = 20` (rounded to a multiple of `p`);
  `component_gap = 4`; `tail_len = 8`; `max_outgoing_components = 4`;
* block transducers: `transducer_q_max = 3`; `transducer_w_max = 8`;
  `transducer_entries_max = 8192`.

Primary background selection scans up to 8 orbits and maximizes
`(velocity_class_count, species_count, -p)`, ties by smallest `(p, word)`;
a rule with zero species keeps the smallest orbit as its declared primary.

---

## 3. Exact evidence (`proved`, bounded)

### 3.1 Background census

* `292,284` minimal-period words tested over the panel with `p <= 14`;
  **397** canonical pure-shift candidate orbits; **4,911** phase-formula checks;
  **0 failures**.
* Per rule candidate orbits: `110:5, 54:6, 184:353, 30:5, 45:5, 22:7, 90:14,
  0:1, 255:1`.
* Rule-110 ether `00010011011111` (`p=14, s=10, signed_s=-4, L=7`) and Rule-184
  `01` (`p=2, s=1, L=2`) verified directly by the phase formula.

### 3.2 Initial object discovery and dedup

* 7,202 seeds tested across the scanned backgrounds; 778 accepted in total;
  111 accepted on the selected primary backgrounds; 99 primary discovery dedup
  events (accepted minus unique species); 0 patch/residue consistency failures.
* **12 canonical species**: Rule 110 two (`q=3,d=2,width=7`,
  `q=7,d=0,width=14`; both `ether_residue_mod_p=0`), Rule 54 four
  (`q=1,d=1`, widths 2,6,10,14, `ether_residue_mod_p=4`, all
  background-relative non-spacetime-rigid), Rule 184 six (`q=1`, `d=±1`,
  widths 1,3, `ether_residue_mod_p=0`).
* Six vacuous rules `[0, 22, 30, 45, 90, 255]` under declared caps (bounded
  negative results).
* Canonicalization invariants: **36 checks, 0 failures** (idempotence,
  temporal-phase rotation, period-`p` translation; three per species).

### 3.3 Iterated `Phi` closure tables

All three nontrivial rules reach a fixed point in **one `Phi` round** (no new
species produced by collisions); 3 rounds in total across the panel.

| rule | species | collision classes | conservation (cols/rank/dim) | status |
|---|---|---|---|---|
| 110 | 2 | free 2, unresolved 1 | 2 / 0 / 2 | `weak_closure` |
| 54 | 4 | free 10 | 4 / 0 / 4 | `strong_closure` |
| 184 | 6 | free 19, annihilation 1, emergent_resolved 1 | 6 / 2 / 4 | `strong_closure` |

Other panel rules: `vacuous` (0 species).

* **34** exact collision probes, **2,210** superposition checks, **3** detected
  interactions. Rule 110's `q=3,d=2` x `q=7,d=0` interaction at `t=32` has
  varying outgoing component count (`unresolved`), matching the Round-11
  obstruction that the discovered language is not closed under interaction.
* Rule 184's two resolved interactions are exact: one annihilation
  (`final_defect_count = 0`) and one `emergent_resolved` to the width-1
  `d=-1` species.
* Conservation nullspaces are exact rational nullspaces of the resolved
  stoichiometry matrices; the test verifies every basis vector annihilates every
  resolved reaction row. All non-resolved rows are excluded and counted.

### 3.4 Cost vectors (separated and deterministic)

Every per-rule and per-round table records separate integer coordinates:

* **seed scan**: backgrounds scanned, seeds tested, seeds accepted, primary
  tested/accepted, other-background accepted, unique species;
* **collision probes**: probes, checks, detected interactions, per-round
  status counts;
* **patch**: initial species patch cells, probe patch payload cells, maximum
  species width;
* **transducer**: 9 built / 3 skipped (`q_or_w_exceeds_cap`), exact
  `transition_entries`, `quotient_states`, `build_rule_evaluations`. The largest
  built table is Rule 110 `q=3,d=2,w=7`: 128 states, 6 input bits, 8,192
  transitions, Moore quotient 88 states, 319,488 rule evaluations. Replay
  against direct ring trajectories: **27 checks, 0 failures**.
* **conservation**: matrices, max rank, max dimension.

### 3.5 Held-out checks

* **Canonicalization:** 36 checks, 0 failures; patch consistency 0 failures.
* **Collision consistency:** for every row, `checks = horizon + 1`, statuses
  agree with final defect/component counts and interaction-time presence.
* **Event-driven vs direct microscopic:** single-species free-flight and
  resolved-pair holdout geometries (changed separation) simulated with the
  independent tuple-ring simulator: **222 checks, 0 failures**. Rule 184 covers
  annihilation, emergent-resolved and free-passthrough predictions; Rule 110 has
  one unresolved table row for which no event-driven prediction is available.
* **Cap changes alter the closure verdict (exact witness):** Rule 110 `weak_closure`
  at `collision_horizon=64` (1 unresolved) becomes `strong_closure` at
  `collision_horizon=16` (interaction missed, 0 unresolved) and `vacuous` at
  `q_max=2` (0 species).
* **Failure/negative controls:** Rule 90 single-seed light cone spans
  `1,3,5,...,31`, first exceeding `span_max=14` at `t=7`, no certificate
  accepted, tuple simulation matches all 16 rows. Width growth and unresolved
  growth are **not observed** under the declared caps (exact bounded negative
  results); reflection-symmetry metadata is recorded per rule.

---

## 4. Limitations and honest scope

* Every count is bounded by the declared caps; changing `p_max`,
  `backgrounds_scan_max`, `horizon`, `seed_len_max`, `q_max`, `span_max`,
  `max_species`, `collision_horizon` or `collision_separation` changes species,
  collisions and closure verdicts (the Rule-110 cap variant witnesses this).
* Carrier boundary is the ring; no open-line/padding transducer boundary is
  built in this bench. Only pure-shift backgrounds are censused; block-shift
  backgrounds are out of scope here.
* Cross-background accepted seeds (accepted on non-primary scanned backgrounds)
  are counted as scan cost but not merged into a multi-background language state.
* The collision table probes only canonical phase-0 instantiations at one
  declared separation (plus one held-out separation for resolved rows); it is
  not a complete scattering catalogue, and unresolved rows are preserved as
  obstruction evidence.
* Transducers are built only under `q<=3, w<=8, entries<=8192`; larger species
  are skipped with an exact reason. Quotient states use the declared edge-bit
  readout.
* No asymptotic, completeness, unbounded-hierarchy, thermodynamic, continuum or
  physical claim is made.

---

## 5. Next step

Use the exact cost vectors and cap-sensitivity witnesses as a regression
benchmark for the Round-12 closure model, Rule-110 closure, panel-classification
and adversarial lanes; extend the collision harness to declared multi-separation
and multi-phase probes when those lanes land.
