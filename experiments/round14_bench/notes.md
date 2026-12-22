# Round-14 lane A4 (`bench`) — deterministic exact organizational-closure benchmark

Owner: `round14-bench`. Round: `14`.
Owned paths: `experiments/round14_bench/`, `tests/test_round14_bench.py`.

Every number in `data/results.json` is produced by exact integer / Boolean /
finite-set enumeration and SHA-256 over finite rings/lines; **no floating point
is used anywhere in this lane**. All claims are bounded by the declared finite
caps in `results.json["caps"]` / `manifest.json["parameters"]`. No asymptotic,
complexity, universality, biological-agency, actual-life, physical-constant,
quantum or relativity claim is made. `organization`, `maintenance`, `repair`,
`recruitment` and `reproduction` are operational terms under the stated finite
definitions.

Reproduce from the repository root (exact, ~5 s):

```bash
python3 -m experiments.round14_bench.run_all
python3 -m pytest -q tests/test_round14_bench.py
```

## 1. Conventions (definitional, exact)

* **ECA rule:** `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`.
* **Ring/line:** cell `i` is bit `i`, cell `0` leftmost; ring neighbours
  `(i-1) mod N`, `(i+1) mod N`; open lines use explicit boundary bits.
* **Shift:** `shift_s(w)[i] = w[(i-s) mod N]` (pattern moves right for `s>0`).
* **Pure-shift background:** minimal spatial period word `w` of period `p` with
  `F_R(w) = shift_s(w)`; temporal period `L = p/gcd(p,s)` (in particular
  `L=1` whenever `s=0`). Phase row in the laboratory frame:
  `w[(i - s*t - phi) mod p]`.
* **Comoving frame:** `Y_t = shift_{-s*t}(X_t)`; the time-independent map is
  `G = shift_{-s} o F_R` with `G(w) = w`, so the comoving defect is
  `E_t = Y_t XOR w`.
* **Molecule (localized rigid defect):** `E_{t+q} = shift_e(E_t)` for a declared
  `q` and comoving displacement `e`; the laboratory displacement per `q` steps
  is `d_lab = e + s*q`. A molecule is canonicalized by
  `(rule, background word, p, s, q, e, anchor_residue, phase masks, phase
  offsets)`, where `phase_offsets` are taken on the *extended* cycle
  (crossing a cycle boundary adds `e`), and time-origin is the lexicographically
  smallest cyclic rotation. Canonical IDs are `R{rule}-M-{sha256(key)[:12]}`.
  The residual translation gauge of a fixed background word is a multiple of
  `p`; `anchor_residue = leftmost defect cell mod p`.
* **Interface (declared sharp domain wall):** on a finite line with exact
  far-phase padding (left phase `0`, right phase `delta`, both evolving by `s`
  per step), a sharp cut interval is the exact set of cuts where the row equals
  the left phase on the left and the right phase on the right; a rigid interface
  has exact cut-interval recurrence `q, d` over `min_checks` checks and satisfies
  `d = s*q (mod p)`. Charge is `delta mod p`. Canonical IDs are
  `R{rule}-I-{sha256(key)[:12]}`. Non-sharp rows are counted, not silently
  discarded.
* **Reaction probe:** an unordered molecule pair (with repetition) is placed in
  the declared *approaching velocity order* (larger laboratory velocity on the
  left) on a ring with the minimum alignment-compatible separation. Exact
  comoving superposition is tested for `reaction_horizon` steps. Outcomes:
  `free` (superposition holds up to the horizon), `annihilation`,
  `emergent_known` (final components match known species phase/alignment),
  `emergent_new` (single rigid component certified outside the vocabulary),
  `foreign` (outside the span/component cap), `unresolved` (none of the above;
  preserved, never forced).
* **Algebraic closure:** `P_{n+1} = P_n union Products(P_n,P_n)` with declared
  rounds/species caps.
* **Self-sustaining core:** greatest subset `S` such that every `x in S` has a
  resolved producing rule whose reactants all lie in `S`, computed by exact
  iterative pruning from the whole vocabulary.
* **Proxies (operational, finite-cap):**
  * *maintenance*: free evolution keeps a non-empty defect within the span cap
    for `proxy_horizon` and re-detects the same canonical species id;
  * *perturbation*: flip declared single defect cells; classify final state as
    `restored` (same species), `decayed`, `spreading`, `other_persistent`
    (rigid different species), `unresolved`;
  * *region damage / autonomous repair*: flip a contiguous arc of declared
    length; `restored` counts as autonomous repair;
  * *neighbor repair proxy*: two copies, flip the left copy; classify whether
    two same-species copies are regenerated;
  * *recruitment proxy*: place an exogenous single-cell resource token to the
    right; classify `independent` (superposition holds), `resource_absorbed_same_object`,
    `transformed_to_known`, `co_present`, `annihilated`, `unresolved`;
  * *reproduction proxy*: (i) free evolution of one object yields at least two
    copies of the same species, and (ii) resolved reaction multiplicity
    `out_count > in_count` (amplification) or synthesis from zero input count.
* **Organizational status label** (declared boolean combination of exact
  coordinate flags, *not* a combined score or vague ranking):
  `vacuous_no_species` -> `interface_only_no_molecule_reactions` ->
  `realized_open_with_unresolved` -> `realized_closure_growing_at_cap` /
  `realized_closure_cap_truncated` -> `realized_closure_resolved_with_proxy_positive`
  / `realized_closure_resolved_with_proxy_negative`. Cost coordinates are
  always reported separately; no scalar ranking is computed.

## 2. Declared panel, constructs and caps

Panel: required `[110, 54, 184, 30, 45, 22, 90, 0, 255]` plus controls
`[8, 170, 204]` (12 rules total). Background census `p_max = 14` for every rule;
background selection policy (rule-only): maximal minimal period `p <= 14`
(Rule 110) or `p <= 8` (all other rules), then maximal temporal period `L`,
then lexicographically smallest word.

Declared concrete constructs: `rule110_glider`, `rule110_shifted_ether_pair`,
`rule184_car`, `rule184_alternating_domain_wall`, `rule90_duplication`,
`rule30_spread` (negative control). Abstract constructs: `ground_table`,
`unary_concatenation` (plus width-capped variant), `chain_grammar_n4`,
`chain_grammar_n8`, `core_pruning_abstract`.

Key caps (all in `results.json["caps"]`): discovery horizon 28, molecule seed
span `<= 6`, `q_max = 8`, `t0_max = 6`, `min_checks = 10`, molecule span cap 24,
max discovered species 24; interface horizon 16, `q_max = 6`, `min_checks = 6`,
max discovered interfaces 32; reaction horizon 24, probe gap 6, component gap 3,
max final components 4; closure max rounds 2, max species 32; proxy horizon 24,
max proxy species 6, max perturb cells 8, region length 3; glider/ether/car/
Rule-90/Rule-30 caps as recorded; sweeps for `q_max`, molecule span, species cap,
reaction horizon, abstract unary rounds and alternative backgrounds.

## 3. Exact results (all finite and bounded)

### 3.1 Background census and selection

`389,712` primitive words tested over 12 rules with `p <= 14`; `69,513` direct
phase-formula cell checks; `0` failures; `5,474` canonical pure-shift candidate
orbits (required 9-rule panel: `397`, matching Round-13 bench). Per-rule
candidate counts: `0:1, 8:1, 22:7, 30:5, 45:5, 54:6, 90:14, 110:5, 170:2538,
184:353, 204:2538, 255:1`.

Selected backgrounds `(word, p, s, L)`:
`110:(00010011011111,14,10,7)`, `54:(00010111,8,5,8)`,
`184:(00000001,8,1,8)`, `30:(00111,5,3,5)`, `45:(00010111,8,6,4)`,
`22:(0001011,7,4,7)`, `90:(0010111,7,2,7)`, `0:(0,1,0,1)`,
`255:(1,1,0,1)`, `8:(0,1,0,1)`, `170:(00000001,8,7,8)`,
`204:(00000001,8,0,1)`.

### 3.2 Molecule and interface discovery

Molecules (comoving rigid defects, seed span `<= 6`, span cap 24): `81` unique
species total over the panel (`110:4, 54:5, 184:24*, 170:24*, 204:24*`; `*` =
discovery truncated at the declared species cap 24; natural Rule-184 unique
count at cap 200 is `98`). `3,441` molecule seed trajectories tested, `284`
accepted, `200` exact seed-alias duplicates, `883` rejected non-rigid, `2,274`
rejected by the span cap, `42,198,741` discovery cell-steps. Rule 110 recovers
the `q=3, d_lab=2, span=7` glider species (`e_ether=-28`) plus the `q=7,
d_lab=0, span=14` molecule and two span-12 `q=3,d=2` species.

Interfaces (sharp walls, `delta in 1..p-1`, 3 cut seeds per delta): `26` unique
species total (`110:3, 54:2, 184:7, 170:7, 204:7`; rules with `p=1` or no rigid
sharp wall have 0). `192` interface seed trajectories tested, `50` accepted
(`24` canonical aliases), `142` unresolved, `2,191` non-sharp rows,
`263,874` interface cell-steps. Rule 110 recovers exactly `Q=8, q=4, d=-2`
(velocity `-1/2`) and `Q=6, q=3, d=2` (velocity `2/3`) plus `Q=12, q=3, d=2`;
all `26/26` interface species satisfy the exact Lemma-2 residue
`d_lab = s*q (mod p)`.

### 3.3 Reaction probes, algebraic closure, cores, charge closure

`925` exact pair probes over the panel: `923 free`, `1 emergent_known`,
`1 unresolved`, `0 annihilation/emergent_new/foreign`. Only Rule 110's selected
background yields non-free probes (`10` probes: `8 free, 1 emergent_known,
1 unresolved`):
* unresolved witness `(R110-M-19e9ec164110, R110-M-465dd2afcae4)`:
  first interaction at `t=19`, separation `27`, final defect count `15`, span
  `20`, `1` component; preserved as `unresolved`;
* emergent-known witness `(R110-M-465dd2afcae4, R110-M-6cc2bea3dbe6)`:
  first interaction at `t=19`, product multiset
  `{R110-M-7cbe62fc58d3: 1, R110-M-465dd2afcae4: 1}`.

Rules `54, 184, 170, 204` have all molecules with identical laboratory velocity
on their selected high-period backgrounds, so all their pair probes are exactly
`free` (co-moving defects); this is an exact bounded consequence of the
declared background selection and is not a general no-reaction claim.

Algebraic closure over the molecule reaction relation reaches a fixed point in
`1` round for each of the five rules with molecules (`closure_new_species_total
= 0`; no `emergent_new` outcome within caps). Iterative core pruning from the
full vocabulary reaches the **empty** core for every panel rule (Rule 110:
history `[4, 2, 0]`; others `[n, 0]`): although Rule 110 has one producing rule,
its reactants include a non-produced species, so no non-empty self-sustaining
molecule core exists within the declared caps. The abstract `core_pruning`
construct separately realizes a non-empty core (`{p, q}`, size 2).

Interface charge closure in `Z_p` (exact subgroup closure): Rule 110 base
charges `{6, 8, 12}` close to `[0,2,4,6,8,10,12]` (size `7`, 1 growth round,
new `[4]`); Rule 54 `{1, 4}` -> size `8` (2 rounds); Rules 184/170/204 charges
`{1..7}` -> size `8` (1 round); vacuous rules -> size `0`. The subgroup formula
`p/gcd(p, generators)` is verified for every rule with non-empty base.

### 3.4 Realization, abstract closure, and separation of closure kinds

`3,633` realization attempts (`3,441` molecule + `192` interface seed
trajectories) verify `107` unique species (`81` molecules + `26` interfaces) by
exact direct simulation; `3299` seed attempts were rejected and counted.
`2,225` held-out checks with `0` failures: `744` ring-step + `1,344` line-step
bitwise vs independent tuple implementations, `15` species replays at doubled
ring width (same canonical IDs), `90` tuple re-simulation steps on sampled
reaction probes, `26` interface residue checks, `6` synthetic closure checks.

Abstract constructs (exact):
* `ground_table`: species `{a,b}`, rules `(a,a)->b`, `(a,b)->c`, `(a,c)->c`;
  closes to `{a,b,c}` in `1` strict growth round (2 iterations to confirm),
  generating grammar size `5`.
* `unary_concatenation`: elementary `{1}`, rule `(x,y)->x+y`, generating
  grammar size `2`; sizes `1,2,4,8,16,32,64` after `0..6` rounds; a width cap
  `<= 2` yields truncated fixed point `{1,2}` while the untruncated next round
  adds `{3,4}` (truncated fixed point is not a global closure certificate).
* `chain_grammar_n4` / `n8`: exactly `n-1` strict rounds (`3` and `7`) before
  the fixed point (tightness witness).
* `core_pruning_abstract`: `{p,q,r,s}` prunes in two changed sweeps to core
  `{p,q}` (history `[4,3,2]`, 2 internal rules, `0` product leaks).

Realization search into the declared CA panel vocabularies:
* ground-table embedding search: `36,516` ordered distinct triples examined,
  **`0` verified**;
* chain-4 embedding search: `81` start species examined, `0` self-reaction
  edges, `0` attempts/verified;
* unary concatenation: obstructed by the declared span cap (width `32` first
  exceeds `molecule_span_max=24` at round 5).
Thus within the declared caps, exact algebraic closure does **not** imply
dynamical realization in the declared molecule vocabularies (a bounded negative
result, not a general impossibility theorem).

### 3.5 Maintenance / perturbation / repair / recruitment / reproduction proxies

Over `27` tested molecule species (all species of Rules 110 and 54; first 6
sorted species of 184/170/204; 3 rules truncated by the proxy species cap):
* maintenance: `702` checks, **`0` failures** (persistence + canonical-id
  re-identification at the horizon);
* single-cell perturbation: `74` tests -> `restored 6`, `decayed 5`,
  `spreading 14`, `other_persistent 42`, `unresolved 7` (Rule 110: `1/2/9/2/6`;
  Rule 54: `5/0/5/5/1`; Rule 184: `0/0/0/17/0`);
* region damage (autonomous repair): `27` tests -> `restored 0`, `decayed 11`,
  `spreading 4`, `other_persistent 11`, `unresolved 1`;
* neighbor-repair proxy: `27` tests -> `regenerated_pair 2` (both Rule 54),
  `single_survivor 20`, `other 5`, `lost 0`;
* recruitment proxy: `27` tests -> `independent 21`, `co_present 1`,
  `annihilated 1`, `unresolved 4`, absorbed/transformed `0`;
* reproduction proxy: `27` free-evolution copy checks -> `0` duplications;
  reaction-multiplicity amplification `0`, synthesis `1` (Rule 110
  emergent-known rule gains a species absent from the input).
These are bounded finite-cap facts: the panel's discovered rigid molecules
persist without perturbation but are not autonomously restored under the
declared single-cell/region damages.

### 3.6 Declared concrete CA constructs (matched to prior committed counts)

* **Rule-110 glider:** ether `00010011011111`, ring `602`, `D0={152,154,155}`,
  `(q,d)=(3,2)`; closed form `X_{3n}[i] = B_{3n}[i] XOR 1[i-2n in D0]` checked
  at `31` block times / `18,662` cells with `0` mismatches; defect spans cycle
  `4,5,7`; single-cell flips on cells `150..157` (horizon `60`, mode width cap
  `7`) give exactly `7 spreading, 1 annihilates` (`0` identical restorations).
* **Rule-110 shifted-ether pair:** ring `1120`, interval `[281,302)` at phase
  delta `8`; exact diff counts `[11, 67, 123, 179, 235, 291]` at
  `t=0,84,168,252,336,420`; piecewise two-domain form holds at all `421/421`
  time slices; left boundary sequence `q=4, d=-2`, `417/417` matches, charge `8`,
  velocity `-1/2`; right boundary `q=3, d=2`, `418/418` matches, charge `6`,
  velocity `2/3`; charges sum `0 mod 14`. Exact cut intervals can have width
  up to `4` because both phases coincide on some boundary cells (recorded).
* **Rule-184 car:** ring `160`, single cell at `20`, `(q,d)=(1,1)`, `61` steps /
  `9,760` cells, `0` mismatches; flips `17..23`: `6` bounded two-particle,
  `1` annihilates (`0` restored single-particle); particle-number conservation
  local identity verified on `8/8` triples, ring identity on `510/510` states,
  single-particle preservation on `36/36` states -> exact obstruction to `1->2`
  particle self-reproduction for Rule 184.
* **Rule-184 alternating domain wall:** ring `80`, `01`, interval `[30,40)`;
  piecewise form verified on `20/20` steps, particle count constant `40` for
  `46` steps; exact finite-ring eventual cycle: transient `35`, cycle length
  `2` (first repeat `t=37`). Bounded rings wrap/annihilate; not an
  infinite-line persistence claim.
* **Rule-90 duplication (reproduction proxy construction):** width-9 line,
  single cell at `4`, all `256` rules scanned -> exactly `16` rules map it to
  two separated single cells at `3` and `5` (bit conditions verified; list
  `[18,26,50,58,82,90,114,122,146,154,178,186,210,218,242,250]`); Rule-90
  Lucas closed form verified on `33` time steps / `2,970` cells with `0`
  mismatches (window `90`, center `45`). This is a finite operational copy
  proxy, not a biological reproduction claim.
* **Rule-30 spread (negative control):** width `200`, single cell at center,
  horizon `30`: spans exactly `2t+1` (final `61`); rigid scan `q<=6, |d|<=6`
  (`234` checks) finds `0` candidates -> no localized rigid mode within caps.

### 3.7 Cap sensitivity and background aliasing (exact witnesses)

* Rule-110 `q_max` sweep: `q_max=2 -> 0` species, `3 -> 3`, `8 -> 4` (the
  slow `q=7, d=0` molecule is missed below `q_max=7`).
* Rule-110 molecule-span-cap sweep: cap `7 -> 1` species, `12 -> 3`, `24 -> 4`.
* Rule-184 species-cap sweep: cap `8 -> 8` (truncated), `24 -> 24` (truncated),
  `200 -> 98` (not truncated; `405` seed aliases).
* Rule-110 reaction-horizon sweep: horizon `12 ->` all `10` probes free;
  horizon `24 -> 8 free, 1 emergent_known, 1 unresolved` (declared interactions
  first occur at `t=19`, so a short horizon misses them).
* Abstract unary concatenation `max_rounds` sweep: `3 -> 8` species,
  `6 -> 64` species.
* Background sensitivity (full pipeline re-run on declared alternative
  backgrounds): Rule 110 `0111` (`p=4,s=2`) -> `4` molecules / `0` interfaces,
  all `10` probes free, status `realized_closure_resolved_with_proxy_positive`
  vs primary `realized_open_with_unresolved`; Rule 54 `0011` (`p=4,s=2`) ->
  `0` molecules / `0` interfaces, `vacuous_no_species` vs primary
  `realized_closure_resolved_with_proxy_positive`; Rule 184 `01` (`p=2,s=1`) ->
  `16` molecules / `2` interfaces and `136` probes
  (`72 free, 26 annihilation, 38 emergent_known`) vs primary `24` molecules /
  `7` interfaces and `300 free` probes (`classification_changed=true`).

### 3.8 Failure and aliasing cases

* Seed aliasing/rejection totals: `3,441` tested, `284` accepted trajectories,
  `81` unique species, `200` canonical aliases, `883` non-rigid rejects,
  `2,274` span rejects; discovery truncated on rules `[170, 184, 204]`.
* Interface aliasing: `50` accepted trajectories -> `26` unique species
  (`24` aliases); `142` unresolved seed trajectories; `2,191` non-sharp rows.
* Rule-54 `0001` temporal cycle `[0001, 1011, 0100, 1110]` (`F^4=0001`,
  `F^2=shift_2`) is **not** pure-shift at `q=1` and is absent from the declared
  pure-shift census (declared failure case, preserved).
* Unresolved reaction probe preserved (`1` witness, listed above); `foreign`
  outcomes `0`; no unresolved outcome is forced into a product class.
* Abstract-vs-dynamical separation: `0` ground-table embeddings verified over
  `36,516` attempts; unary concatenation obstructed by the width cap.
* Rules with `p=1` (`0, 8, 255`) have no interface charge deltas (0 interface
  species).

### 3.9 External committed-data comparison (read-only provenance)

After computing all results independently, the lane reads committed Round-12/13
JSON files as data only and records SHA-256/bytes in
`results.json["external_data_comparison"]["provenance"]`:

| source | sha256 | bytes |
|---|---|---:|
| `experiments/round13_bench/data/results.json` | `6fadab34c1fe3b327e560a7a27856e1cf6f96605299ecbfa22827f6ce4c10f9b` | 304303 |
| `experiments/round13_closure_chemistry/data/results.json` | `9a68b88c09d4c6becc900b27fac5b82084e9367d31af1807f2f8d8e35183376c` | 2137043 |
| `experiments/round13_cybernetics/data/results.json` | `8b1d683e34e578ebe706730feeb7e49f039bf62578f3b148a5db38d2fb27009c` | 79921 |
| `experiments/round13_unified/data/results.json` | `2bf906153bf74d9cf40e779955d684c5a51e040d54223d7fdb3a993653c0fd66` | 272583 |
| `experiments/round12_bench/data/results.json` | `da7a5f0f6c152f17d63e9096bdbe8542340ae789217963a6ea0d8d2dcfb6b496` | 121178 |

`34` field comparisons (census candidate counts, selected backgrounds, glider
and car certificates, Rule-90 duplication list/Lucas, Rule-30 spans, Rule-110
ether/witness charges/velocities/diff counts, Round-12 candidate totals) all
match with **`0` failures**.

## 4. Limitations and non-claims

* Every statement is bounded by the declared panel, caps, backgrounds, seeds,
  horizons, ring/line widths and construct set; no asymptotic, completeness,
  universality, complexity or physical claim follows.
* Discovery is a declared bounded seed-scan pipeline (span `<= 6` seeds, span
  cap `24`, `q_max=8`, `t0_max=6`) and is not exhaustive; species counts and
  reaction profiles are cap- and background-dependent (Sec. 3.7).
* The selected high-period backgrounds for Rules 54/184/170/204 make all
  discovered molecules co-moving (`d` identical), so all their pair probes are
  free; the alternative-background runs show rich reactions for Rule 184 `01`.
  This is a declared background-gauge limitation, not a general no-reaction
  result.
* Sharp interfaces only: the interface scan admits exact (zero-mismatch)
  piecewise walls on a finite line; non-sharp walls are counted as unresolved
  rows, not classified into species.
* Reaction probes place pairs at one declared minimum separation and the
  declared approaching velocity order; only the declared two-body probes (with
  repetition) are covered. Multi-body collisions, other alignments and other
  separations are not covered.
* The organizational status labels are declared boolean combinations of exact
  coordinate flags; they are not a scalar ranking, physical energy, protocol
  cost or biological classification.
* Maintenance/perturbation/repair/recruitment/reproduction are finite-cap
  operational proxy tests at the declared cells/horizons; they do not
  establish general error correction, agency, life or self-reproduction.
* Rule-110 glider/shifted-ether and Rule-184/Rule-90/Rule-30 constructs match
  prior committed counts exactly; this is independent reproduction of declared
  instances, not a proof about all instances.

## 5. Next step

Use this harness as the Stage-A/B acceptance benchmark for the merged
Round-14 formalisms and discovery/perturbation/reproduction lanes: feed each
lane's declared definitions and witnesses into the same exact coordinates
(discovery/reaction/closure/core/realization/proxy/held-out/aliasing/cap
sensitivity) and treat any exact-count or classification mismatch as a
reconciliation item. Priority extensions: (i) multi-separation/multi-phase
reaction probes; (ii) interface-inclusive reaction tables on finite lines;
(iii) wider-seed discovery with declared caps to test whether Rule 110's core
stays empty; (iv) regeneration/recruitment constructions where autonomous
restoration or resource uptake is positive rather than negative.
