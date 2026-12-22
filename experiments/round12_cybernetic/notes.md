# Round-12 lane B3 — `cybernetic-criterion`

Owner: `round12-cybernetic`. Round: `12`.
Owned files: `experiments/round12_cybernetic/` and `tests/test_round12_cybernetic.py`.

**Status labels used below:** `proved` (explicit argument, exact finite checks
inside declared caps), `bounded evidence` (exact finite computation under
declared caps only), `refuted` (explicit counterexample to a stated claim).
Bounded scans never establish unbounded or asymptotic claims.

**Evidence type:** exact Boolean / integer / rational (`fractions.Fraction`)
arithmetic, deterministic loops and SHA-256 over ASCII serializations. No
floating point, no randomness, no wall-clock dependence.

Reproduce from the repository root:

```bash
python3 -m experiments.round12_cybernetic.run_all          # ~40 s, writes data/results.json + manifest.json
python3 -m pytest -q tests/test_round12_cybernetic.py
```

Data consumed as data (hashes recorded in `data/results.json["data_sources"]`):

* `experiments/round12_closure_model/data/results.json` — merged A1 Stage-A
  output; used only for the Round-11 Rule-110 growth-round witness (T7).
* `experiments/round12_bench/data/results.json` — merged A6 output; used only
  as a cross-check (every number in this lane is recomputed by this lane's own
  code; species ids, collision-status counts and verdicts agree on all 9 panel
  rules).

`experiments/round12_rule110_closure/` and `experiments/round12_panel_closure/`
were named in the lane assignment but are **not present in this worktree**
(Stage-A merge here contains only `round12_closure_model` and `round12_bench`);
the panel closure computation is therefore performed independently in this lane.

---

## 1. The cybernetic question

A **universe** is `U = (R, b)` — an ECA rule `R` with the canonical convention
`f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1` on a ring (cell `i` is bit `i`, cell 0
leftmost, neighbours `i-1, i+1 mod N`, `shift_s(w)[i] = w[(i-s) mod N]`) and a
declared pure-shift background `b = (word w, period p, shift s)` with
`F_R(w) = shift_s(w)`, temporal period `L = p/gcd(p,s)` and phase formula
`F_R^t(w)[i] = w[(i - s t) mod p]`. Defects are `D_t = X_t XOR B_t` and the
comoving defect is `E_t = shift_{-s t}(D_t)`.

A **representation** is the tuple

```
eta = (background b, species equivalence ~, width cap W, period cap Q,
       horizon H, discovery procedure (seed_len_max, scan caps),
       background-selection objective, readout)
```

A **description candidate** for `(U, eta)` is `D = (S, kin, T, gamma)`:

* `S` — a finite set of **canonical species** (a periodic localized defect
  trajectory `D_{t+q} = shift_d(D_t)` with minimal window width `<= W`,
  canonicalized up to temporal phase shift, background-orbit phase and
  translation by whole background periods; reflection is **never** quotiented in
  this lane because it is not a symmetry of a directional rule — Round-11
  Rule-110 refutation preserved);
* `kin` — **free-flow kinematics**: `q`, `d` per species, exact at every declared
  alignment (anchors `a0 + k p`; a translation by a non-multiple of `p` is *not*
  an alignment because the background is only `p`-periodic);
* `T` — the **collision (reaction) table** on declared interaction keys with
  outcomes in `S` or `annihilation`;
* `gamma` — the **coverage/separation declaration**: which configurations of
  possibly composite instances are in the description's domain.

A description is **finitely closed** (cybernetically adequate) when it is finite,
its kinematics are certified, its interaction algebra is total on its declared
domain, its coverage declaration holds, and an event-driven simulator built from
it reproduces microscopic ring evolution.

### 1.1 Candidate conditions (decidable, exact)

| predicate | exact meaning | where computed |
|---|---|---|
| `FIN` | the species class discovered inside the caps is finite and no species was dropped by `max_species` or escaped `W`/`Q` | `discovery.closure_for_rule` |
| `FF` | exact one-step certificate `D_{t+q} = shift_d(D_t)` holds at every declared alignment and every temporal phase, for every `s in S` | `criteria.free_flow_certificate` |
| `TOT` | every declared pair key resolves inside `S` (no `unresolved`, no `foreign`) | `discovery.probe` |
| `SEP` | the separation/coverage hypothesis holds: a resolved row's outcome class, outgoing species multiset and interaction time are invariant under a declared separation change `sep0 -> sep0 + 2p` with the horizon shifted by `2p/|v_b - v_a|` | `suffcheck.separation_holdout` |
| `FIX` | `Phi(L) = L`: some closure round adds no new species | `discovery.closure_for_rule` |
| `ESC` | a product escapes the declared class (`foreign`, or a species dropped by the cap) | `discovery.probe` |

`FIN` is reported `False` for a vacuous universe (an empty species class is not a
closed description of subsystems); the verdict precedence below checks
`species absent` first, so this convention is only visible in the predicate
vector.

Derived predicates: `STRONG := FIN & FF & TOT & SEP & FIX & !ESC`,
`WEAK := FIN & FF & FIX & !TOT`, `HIER := !FIX`, `FOREIGN := ESC`,
`SUFFICIENT := FIN & FF & TOT & SEP`.

### 1.2 Verdict precedence (declared)

```
vacuous > strong_closure > non_closure_foreign > hierarchy_bounded > weak_closure > undetermined_within_caps
```

with the conditions `species absent` / `STRONG` / `ESC` / `!FIX` /
`FIN & FF & FIX & !TOT` / otherwise.

### 1.3 Logical relationships (exact, 64 models)

`criteria.enumerate_logical_relations` enumerates all `2^6 = 64` base-predicate
assignments, evaluates the 5 derived predicates, and decides all `11 x 10 = 110`
implications: **15 valid implications, 95 refuted with explicit countermodels**.
The valid implications are exactly

```
STRONG  => {FIN, FF, TOT, SEP, FIX, SUFFICIENT}
SUFFICIENT => {FIN, FF, TOT, SEP}
WEAK    => {FIN, FF, FIX}
ESC <=> FOREIGN
```

So the six base predicates are pairwise logically independent: **none of the
closure verdicts follows from any proper subset of the others**. In particular
`TOT => SEP` is false in the truth table *and* concretely refuted by Rule 184
(§5.3), and `FIN => TOT`, `FIX => TOT`, `SEP => TOT` are concretely refuted by
Rule 110 (unresolved pair; also classified differently at a changed separation).
Verdict functionality of the declared precedence is verified on all 64 models
(`verdict_functional = true`).

---

## 2. Theorem S (sufficiency) — `proved`

**Theorem S.** Fix a declared representation `eta` and a ring width `N` a
multiple of the background period `p`. Assume

* **H1 (background/ring)** the CA uses rule `R` on the declared background
  trajectory `B_t`, initial row `X_0 = B_0 XOR` XOR of the declared species
  instances, ring within caps (no self-aliasing, no boundary mismatch);
* **H2 (catalogued species / FF)** every instance is a member of `S` placed at a
  declared alignment, and its exact free-flow law `D_{t+q} = shift_d(D_t)` is
  certified;
* **H3 (table coverage / TOT)** every interacting pair of `S` has a resolved
  table row (not `unresolved`, not `foreign`, not absent);
* **H4 (non-overlap / SEP)** instances are pairwise separated outside collision
  windows, and the row's outcome class does not depend on the declared
  separation (the coverage hypothesis);
* **H5 (caps/observation)** horizon, event and width caps are respected and
  observations are taken at integer times outside collision windows;
* **H6 (outgoing certificate)** the row's outgoing configuration at its last
  tail time is the XOR of members of `S` at the recorded anchors;

then the event-driven simulator — advance all instances along the certified
kinematics to the earliest contact, apply the certified row, repeat — reproduces
the microscopic ring evolution bit-for-bit outside collision windows for every
horizon and every configuration of pairwise separated instances.

**Proof (induction on event intervals; identical skeleton to the Round-11
`round11_simulator` reproduction theorem H1–H6).** *Base:* at `t = 0`, H1 gives
`X_0 = B_0 XOR` XOR of the instances and H4 makes their supports disjoint, so the
predicted defect equals `X_0 XOR B_0`. *Free interval:* on `[t_cur, t_e)` no
pair has reached contact, so by H2 and background periodicity the frame update is
exact at every single step and `X_t = B_t XOR` XOR of the predicted instances
(induction over single steps). *Event step:* at `t_e` the incoming pair is in a
configuration covered by H3; by H4 no third instance's light cone meets the
collision patch, so the local evolution equals the isolated two-instance probe
(CA locality), and by H6 the defect at the row's tail time equals the XOR of the
recorded outgoing instances; the invariant is re-established for the next
interval. *Observation semantics:* at any time outside a window the state is
evaluated from the unique free segment, and H4 disjointness gives the instance
decomposition. ∎

**Exact instance checks** (`data/results.json["suffcheck"]`): `FF` 396 checks
(110/54/184) **0 failures**; `SEP` hold-out 34 rows, **1 failure** (exactly the
Rule-110 unresolved pair, §5.2); event-driven reproduction **2259** bit-level
checks against direct exact ring evolution for `q = 1` species, **0 failures**:
Rule 54 770 checks (10 resolved rows), Rule 184 1489 checks (21 resolved rows,
covering `free_passthrough`, `annihilation` and `emergent_resolved`), Rule 110
0 checks (1 unresolved row blocked the table; 2 rows skipped by the declared
`q = 1` restriction on the kinematic advance).

**Mis-alignment negative control:** instantiating any species at anchor offset
`+1` (a non-alignment, since the background is only `p`-periodic) makes the law
fail at every alignment probe for all 10 species of Rules 54/184
(`misaligned_probe.law_holds_when_misaligned = false`); `FF` is therefore
alignment-sensitive, as H2 requires.

**Scope.** The theorem is conditional on H1–H6 and on the finite table
certificates; it is **not** a statement about all configurations. H4 fails for
touching composites (§5.3), and Rule 110 fails both TOT and SEP.

---

## 3. Theorem O (obstruction) — `proved`, with the compactness caveat

**Theorem O1 (bounded obstruction).** If a closure round inside the declared caps
produces a product that escapes the declared width/period class (`ESC`), or the
round cap is reached while new species are still being added (`!FIX`), then no
description inside that cap family is strongly closed (truth table: `ESC =>
!STRONG`; `HIER = !FIX`).

**Theorem O2 (width obstruction).** Let a declared representation admit an
infinite family `{s_k}` of pairwise inequivalent **irreducible** rigid species
with strictly increasing minimal width `W_k -> infinity`. Then no finitely closed
description with a bounded species class exists: a finite species set `S` has
`W* = max_{s in S} width(s)`, and any `s_k` with `W_k > W*` is not covered, so
either `S` is infinite or the description fails to cover a persistent subsystem.
(Bounded form: any family member of width `> W` escapes the class
`criteria.obstruction_bounds`.)

**Proved instance (strongest available): Rule 90.** Fix the uniform background
`b = 0`. Rule 90 is additive over GF(2): defects evolve under
`A = S_{-1} + S_{+1}`, and `A^{2^m} = S_{-2^m} + S_{+2^m}`. For any non-zero
finite defect `D_0`, at `t = 2^m` the defect is `shift_{-2^m}D_0 XOR
shift_{+2^m}D_0`, which for `2^{m+1} >` span of `D_0` has two disjoint non-empty
copies and therefore span `>= 2^{m+1}`. Hence **no bounded-width rigid defect
exists at all** relative to the uniform background: Rule 90 has no finite
species-level description in *any* width cap (proved; the argument is taken on
rings wider than the claimed width bound plus `2^{m+1}`, so the two copies
cannot wrap around and cancel). Machine check: the exact
span sequence of a single seed is `2t+1` for `t = 0..15`
(`1, 3, ..., 31`) with `tuple_simulation_matches = true`, first exceeding
`span_max = 14` at `t = 7`; the bounded census finds **0** species on all 14
background orbits with `p <= 14` and `span <= 14`.

**A naive strengthening is refuted.** "Unbounded species census ⇒ no finite
closed description" is **false**:

* **Rule 204 (identity)** on the background `0` has an infinite rigid species
  family (every finite word is an exact `q = 1, d = 0` defect: `D_t = D_0`), so
  the canonical *census* is unbounded in width. Yet every `k`-cell word is the
  XOR of `k` copies of the one-cell generator at disjoint anchors
  (`rule204_identity_family` verifies widths `1..6`, 0 failures), and the
  one-generator description (free flow, all pairs `free_passthrough`) is **exact
  for every configuration and every horizon** because `F_204` is the identity.
  Machine check: within the declared caps the discovered 8 species have
  **1 generator** and 7 composites; verdict `strong_closure`,
  36 `free_passthrough` rows.
* **Rule 54** at `span_max = 30` reports **7** species (widths
  `2, 6, 10, 14, 18, 18, 22`) — 4 of them wider than the declared `span_max = 14`
  — yet the irreducible generator set is **2** species (widths 2 and 6) and every
  wider species decomposes into 2–3 placements of the same-velocity generators at
  residue-consistent anchors (`obstruction_instances.rule54_wider_span_census`).
  Verdict stays `strong_closure`.

So the obstruction must be stated on **irreducible** species (generators), and
`FIN` in the criterion is about the generator class, not about a census produced
by a bounded seed scan. This lane's `criteria.generator_analysis` decides
irreducibility exactly (same `(q,d)`, residue-consistent anchors, disjoint
supports, `k <= 4`).

**Theorem O3 (compactness gap) — `proved`.** No finite round-by-round record of
strictly increasing widths decides unboundedness: for `K = 3` growth rounds and
widths bounded by 14 there are exactly `C(14,3) = 364` strictly increasing
histories and *every* one of them has both a bounded continuation (constant from
then on) and infinitely many unbounded continuations
(`criteria.compactness_gap`). An unbounded no-go therefore needs an extra
**uniformity** hypothesis: an explicit parameterised family with a proof for every
`k` (as Rule 90 at `t = 2^m` above), or König's lemma over a finitely branching
derivation tree together with certificates at every depth. A bounded round scan
supplies neither. (Equivalently: `bounded evidence ≠ unbounded conclusion`.)

---

## 4. Failure precisions (Theorem P) — each `proved` by an exact witness

| hypothesis | exact witness | result |
|---|---|---|
| `not FIN` (width) | Rule 90 single seed, span `2t+1`, cap 14 exceeded at `t = 7`; proved no bounded-width rigid defect | no certificate accepted |
| `not FF` | Rule-110 species `R110-5ae936beac9d` with `d` off by one (`q=3,d=3`) and with `q` off by one (`q=4,d=2`): 33/33 checks fail each | both perturbations refuted |
| `not TOT` | Rule 110 pair `R110-5ae936beac9d x R110-b172d9ca65a4`, separation 28, horizon 64: interaction at `t = 32`, tail component counts `[2,2,1,1,1,1,1,1]` (varying) | `unresolved`, simulator row blocked |
| `not SEP` | Rule 184 touching composite at offset `+1` (§5.3); and Rule 110's unresolved row becomes `foreign` at separation `+2p` | coverage hypothesis genuinely independent |
| `not FIX` | Rule-110 committed Round-11 round: 3 new species (widths 38, 37, 20) vs widest input width 27 | one growth round (bounded) |

---

## 5. Panel classification and intrinsic vs representation-dependent

### 5.1 Verdicts (own computation, caps in `data/results.json["caps"]`)

Caps: `p_max = 14`, `backgrounds_scan_max = 8`, `ring_width_min = 96`,
`horizon = 28`, `seed_len_max = 4`, `q_max = 8`, `d_max = 4`, `span_max = 14`,
`min_rigid_checks = 8`, `max_rounds = 3`, `max_species = 8`,
`collision_horizon = 64`, `collision_ring_width_min = 256`,
`collision_separation = 20`, `component_gap = 4`, `tail_len = 8`,
`max_outgoing_components = 4`.

| rule | verdict | FIN FF TOT SEP FIX ESC | species | generators / composites | background `(word,p,s)` | round rows | record sha256 |
|---|---|---|---|---|---|---|---|
| 110 | `weak_closure` | T T F F T F | 2 | 2 / 0 | `00010011011111`, 14, 10 | free 2, unresolved 1 | `454c1ffe46a3` |
| 54 | `strong_closure` | T T T T T F | 4 | 2 / 2 | `00010111`, 8, 5 | free 10 | `0fe96c5e9065` |
| 184 | `strong_closure` | T T T T T F | 6 | 4 / 2 | `01`, 2, 1 | free 19, annihilation 1, emergent 1 | `83a0dc8ab5da` |
| 30 | `vacuous` | F T T T T F | 0 | 0 / 0 | `0`, 1, 0 | — | `3f66c19bb3c3` |
| 45 | `vacuous` | F T T T T F | 0 | 0 / 0 | `001`, 3, 0 | — | `d014f8c3655a` |
| 22 | `vacuous` | F T T T T F | 0 | 0 / 0 | `0`, 1, 0 | — | `43c2dc219862` |
| 90 | `vacuous` | F T T T T F | 0 | 0 / 0 | `0`, 1, 0 | — | `842169cd23ba` |
| 0 | `vacuous` | F T T T T F | 0 | 0 / 0 | `0`, 1, 0 | — | `82cb87cab078` |
| 255 | `vacuous` | F T T T T F | 0 | 0 / 0 | `1`, 1, 0 | — | `116501da109d` |
| 204 (witness, background `0`) | `strong_closure` | T T T T T F | 8 | 1 / 7 | `0`, 1, 0 | free 36 | `d755bdb4412a` |

Totals: 10 rules classified, 20 species, 9 irreducible generators, 11
composites, 660 `FF` checks, 70 `SEP` hold-out comparisons, 1 `SEP` failure (the
Rule-110 row). All 9 panel verdicts and species-id sets agree with the merged
`round12_bench` data (independent reproduction).

### 5.2 Intrinsic (proved) statements — independent of caps and procedure

1. **Rules 0 and 255 are vacuous (proved).** `F_0(w) = 0` and `F_255(w) = 1` for
   every word, so the only pure-shift background is the uniform word
   (`p = 1, s = 0`) and every defect vanishes after one step. Exhaustive check on
   all `2^8 = 256` ring configurations per rule: every configuration maps to the
   uniform row in one step and stays there.
2. **Rule 90 has no bounded-width rigid defect (proved, §3).** Machine check:
   span `2t+1`, `t <= 15`; census 0 species on 14 orbits.
3. **Rule 204 has an infinite species census but an exact one-generator
   description (proved).** Machine check: widths `1..6` rigid under identity and
   each decomposes into `k` one-cell generators.
4. **Rule 54's wider census is generated by two irreducible species (bounded
   evidence at `span_max = 30`).**
5. **Rules 30, 45, 22, 90 are vacuous only as a bounded negative result** (0
   species on up to 8 scanned orbits with `p <= 14`, `span <= 14`,
   `horizon = 28`); no proof of absence is claimed for 30, 45, 22.

### 5.3 Representation-dependent verdicts — explicit flip witnesses

* **W1 — cap flip (Rule 110).** Declared caps: `weak_closure` (1 unresolved,
  `collision_horizon = 64`). With `collision_horizon = 16` the single interaction
  is never observed (all 3 rows `free_passthrough`) → `strong_closure`. With
  `q_max = 2` neither species is discovered → `vacuous`. Verdict flips twice on
  the same rule.
* **W2 — background flip (Rule 54).** Background `0`: `vacuous` (0 species).
  Background `0011`: `vacuous` (0 species). Background `00010111` (its period-8
  ether, `p = 8, s = 5`): `strong_closure`, 4 species, 2 generators, 10
  `free_passthrough` rows. The same rule is a no-subsystem universe and a
  strongly closed particle universe depending only on the declared background.
* **W3 — discovery-procedure flip (Rule 184).** `seed_len_max = 1` reports 2
  species (both width 1); `seed_len_max = 4` reports 6 species (widths 1 and 3).
  The discovered set and canonical ids change; the verdict does not
  (`strong_closure` in both). This is why `FIN` in the criterion is stated on the
  irreducible generator class: at `seed_len_max = 1` the generator count is 2,
  at `seed_len_max = 4` it is 4, because width-3 species `[0,1,2]` are *not*
  decomposable from residue-consistent width-1 placements, while `[0,2]` is.
* **W4 — equivalence-relation flip (Rule 204, reflection).** Rule 204 is
  reflection symmetric (`reflected_rule(204) = 204`). Declaring reflection inside
  the species equivalence merges the mirror pair `R204-9b41173cecda`
  (`patch [0,1,3]`) with `R204-7e017bcb8369` (`patch [0,2,3]`): 8 species → 7
  classes. For every asymmetric panel rule the quotient is refused
  (`reflection_symmetric = false`; Rule 110: `reflected_rule(110) = 124 != 110`).
* **W5 — objective flip (Rule 184 background selection).** The declared objective
  `(velocity_class_count, species_count, -p)` selects `01` (2 velocity classes,
  6 species) over `001` (11 species), `0001`/`0111` (17 species) and `00001`
  (23 species), all of which have a single velocity class. Ranking by species
  count alone would select a different universe with a different language.
* **W6 — coverage/separation flip (Rule 184, touching composite).** The declared
  separated table is total (`strong_closure`, 21/21 rows resolved), but the
  touching placement of the two width-1 species at relative anchor offset
  `+1` produces a defect of **82 cells** at `t = 40` on the 128-ring
  (`interaction_time = 1`, 1 component) — far above `span_max = 14` —
  classified `foreign`. Offset `+3` is `free_passthrough`. So `TOT` on declared
  keys does **not** imply `SEP`: the coverage/separation hypothesis is a genuine
  independent hypothesis, and a description closed at the species level can still
  be open at the level of touching composites.

### 5.4 Row-11 growth witness (T7, bounded evidence)

From the committed `round12_closure_model` data (source sha256 recorded in
`data_sources`): the input Rule-110 species set has 7 members with widths
`[7, 12, 12, 14, 14, 16, 27]` (max 27); one `Phi` round adds 3 canonical species
`R110-19f59f8ec126` (`q=30, d=-8, w=38`), `R110-3d4e233537d7` (`q=7, d=0, w=20`),
`R110-590cfe045843` (`q=4, d=-2, w=37`) with max width 38 > 27, and outcome counts
annihilation 96 / emergent_resolved 238 / unresolved 210. That is **one** growth
round with strictly increasing irreducible width — bounded evidence for a
hierarchy step, **not** an unbounded-hierarchy proof (and, per T3, not even
evidence about irreducibility, because the committed record carries no patches).
Within this lane's own caps, Rule 110 is a round fixed point after discovery
(no new species at all), so the growth round is only visible with the Round-11
caps (`q_max = 32`, `width_max = 40`, `horizon = 220`, 544 table keys).

---

## 6. Honest synthesis: what the criteria prove and what they leave open

**Proved.**

* Sufficiency (`T1`): within a declared representation, `FIN & FF & TOT & SEP`
  imply event-driven reproduction for all horizons and all pairwise separated
  configurations (induction; aligned with Round-11 H1–H6; 2259 exact bit-level
  reproduction checks, 0 failures).
* The six closure predicates are logically independent; no verdict follows from a
  proper subset of the others (64-model truth table, 15 implications, 95
  countermodels, several with concrete panel witnesses).
* Obstruction (`T2`/`T3`): escaping the declared class, or an unbounded family of
  **irreducible** species, precludes a finite bounded-width description;
  proved for Rule 90 with no width bound at all.
* Compactness gap (`T4`): finite round-by-round width growth never decides
  unboundedness; a uniform scheme is required.
* Every hypothesis failure has an exact finite witness (`T5`).
* Representation dependence (`T6`): verdicts flip under a change of cap,
  background, discovery procedure, equivalence relation, objective, or coverage
  declaration (W1–W6, all exact).

**Left open (and why).**

* No infinite family of **irreducible** species with unbounded width and a
  uniform generative proof is available in this lane (Rule 54's wider species and
  Rule 204's family are composites; Rule 110's growth is one bounded round).
  Hence **no unbounded-hierarchy / non-closure theorem is claimed for any
  interacting rule**; only the bounded obstructed statements and the Rule-90
  no-species theorem are proved.
* The sufficiency theorem is conditional on H4 (non-overlap). Touching
  composites (W6) are outside it, and a description that must cover arbitrary XOR
  superpositions of its species is **not** closed for Rule 184 either.
* `FF` is checked on the declared alignment gauge; `SEP` is checked at one
  held-out separation (`+2p`) and one held-out horizon shift. Both are bounded
  certificates, not universal quantifications over all alignments and
  separations.
* The kinematic advance in `suffcheck` is implemented for `q = 1` species only;
  Rule 110's `q = 3, q = 7` rows are therefore skipped (2 rows) or blocked (1
  unresolved row). Reproduction for `q > 1` instances is asserted by Theorem S,
  not machine-checked here.
* `FIN` is relative to the declared discovery procedure and caps, and the
  generator notion is relative to the declared equivalence (W3, W4). The
  intrinsic statements of §5.2 are the only representation-independent ones.
* Rule-204's one-generator argument relies on `F_204` being the identity; it does
  not transfer to interacting rules.

**Negative controls recorded.** Rule 90 light cone (no certificate accepted);
mis-aligned alignment probes for all 10 species of Rules 54/184; reflection
quotient refused for asymmetric rules; vacuous rules listed; Rule-184 touching
shock classified `foreign`; Rule-110 separation-dependent classification.

---

## 7. Caps, counts, limitations, next step

* **Bounded counts:** 10 rules classified; 4 closure rounds total; 20 species; 9
  irreducible generators; 11 composites; 64 logical models; 660 panel `FF`
  checks; 70 panel `SEP` comparisons; 396 sufficiency `FF` checks; 34 `SEP`
  hold-outs; 2259 bit-level reproduction checks; 1 `SEP` failure (Rule 110).
* **Limitations.** All evidence is bounded by the caps above; ring-only boundary
  model (no open-line padding); pure-shift backgrounds only (block-shift orbits
  such as the Round-11 Rule-54 4-cycle ether `0001` are out of scope);
  `collision_separation = 20` with phases fixed at each species' canonical
  residue; `q = 1` restriction in the reproduction check; generator search depth
  `k <= 4` and window confined to the species' own support span.
* **Next step.** Feed `criteria.generator_analysis` and the `FF`/`SEP`
  certificates into the Round-12 adversarial lanes (C1/C2) and into
  `round12_hierarchy`: the open target is a *uniform* generative scheme producing
  irreducible species of unbounded width (or a proof that none exists), and a
  separated-composite coverage theorem extending H4 to a declared interaction
  radius so that W6-type touching configurations are either covered or excluded
  by an explicit declaration.
