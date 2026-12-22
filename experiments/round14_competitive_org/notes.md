# Round-14 lane `competitive-org` — competitive spatial organization probe

Owner: `round14-competitive-org`.  Owned paths:
`experiments/round14_competitive_org/` and
`tests/test_round14_competitive_org.py`.

Reproduce from the repository root:

```bash
python3 -m experiments.round14_competitive_org.run_all
python3 -m pytest -q tests/test_round14_competitive_org.py
```

`run_all` takes about 7 seconds and writes only this lane's
`data/results.json` and `manifest.json`.  All arithmetic is exact integer /
Boolean / finite-set / finite-state enumeration plus SHA-256 over deterministic
ASCII.  No floating point, no random sampling, no wall-clock dependence and no
cross-lane code imports are used.  Every bounded scan is reported with its
declared caps and is never presented as an asymptotic or non-existence claim.

Status labels used below: **proved** (exact finite certificate or finite exact
enumeration), **independently reproduced** (fresh code matching a committed
prior value/hash), **refuted** (exact finite witness against a naive claim),
**conjectural** (open question, not proved), plus explicit bounded statements.

## 1. Canonical conventions

- **ECA rule:** `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`.
- **Row integer:** cell `i` is bit `i`; cell 0 is the leftmost character.
- **Ring/line:** ring neighbours `(i-1) mod N`, `(i+1) mod N`; open line cells
  `0..N-1` with declared constant boundary padding; synchronous radius-one
  update.
- **Shift/background:** `shift_s(w)[i] = w[(i-s) mod p]` (pattern moves right
  for `s>0`); a pure-shift background `w` of minimal period `p` satisfies
  `F_R(w) = shift_s(w)` with temporal period `L = p/gcd(p,s)`.  Phase `phi`
  pattern `phase_phi[i] = w[(i-phi) mod p]`, i.e. `rotate_int(word_int, phi, p)`.
- **Interface:** a sharp phase wall at cut `c` has a unique phase `phi_L` on
  the left window `[c-W, c)` and a unique phase `phi_R != phi_L` on the right
  window `[c, c+W)`, with declared window `W`; its charge is
  `(phi_R - phi_L) mod p`.  Consecutive candidate cuts with gap `<= W` and the
  same phase pair are one cluster (alignment slack).  This is a declared
  window detector; counts are exact for the declared window and row.
- **Frame:** all statements are in the laboratory ring frame.  Canonical cycle
  classes are taken modulo spatial translation (`min_rotation`, Booth O(N)).
  No ether-frame/velocity claim is made beyond the measured cycle period and
  shift.
- **Restoration:** perturbed row `y_t` restores iff `y_t == shift_s(cycle_row[u])`
  for some unperturbed cycle state `u` and shift `s`.  An *exact* rejoin has
  `u == t_restore` and `s == 0`; any other `(u, s)` is a *gauge* rejoin (same
  cycle, different time origin and/or spatial alignment).  A state already on
  the cycle at `t = 0` is an *initial gauge-equivalent representative*, not
  dynamic repair.
- **Recruitment:** an exogenous phase droplet of charge `q` inserted at a
  declared cut introduces two walls with charges `(q, -q mod p)`; it is
  recruited iff the enlarged row enters an exact canonical cycle within the
  declared horizon with more persistent interfaces than before.
- **Algebraic closure:** `P_{n+1} = P_n U Products(P_n, P_n)` with species-set
  semantics (a reaction is enabled iff its incoming species set is contained in
  `P_n`), bounded by `max_rounds`; a non-fixed point at the cap is labelled
  `cap_truncated`.
- **Organizational maintenance (declared operational predicate):** persistence
  AND recurrent internal interactions AND at least one declared maintenance
  operation (autonomous repair witness above zero OR exogenous resource
  recruitment into the ongoing organization).  Components are reported
  separately so a weak gauge-only repair cannot be mistaken for robust
  self-maintenance.

## 2. Prior committed data parsed as data (provenance)

| source | sha256 | bytes |
|---|---|---:|
| `experiments/round12_cycle/data/results.json` | `753b9a906e32d17504824cbb03f76856357e787da0705205cc3cee28ce2e2983` | 10,709 |
| `experiments/round13_closure_chemistry/data/results.json` | `9a68b88c09d4c6becc900b27fac5b82084e9367d31af1807f2f8d8e35183376c` | 2,137,043 |

Extracted fields used for independent comparison: Round-12 Rule-54 p=8 ring-320
configuration (`base_period=250`, `base_shift=238`, background `00010111`,
`s_raw=5`, `s_signed=-3`, event onsets `[42,87,132,163]`, pair lookup
`I4+I1 -> I1+I4` elastic 2->2); Round-13 Rule-54 registry
(interface charges `[1,2,4]`, velocities `[-1/3,1/1]`, species total 11).
No prior code is imported.

## 3. Rule-54 `p=8` multi-domain organization witness (Stage A candidate)

**Configuration (declared):** Rule 54 on ring `N = 320`, pure-shift background
`w = 00010111` (`p=8`, `s_raw=5`, `s_signed=-3`, temporal period `L=8`),
cyclic walls `(cut, charge)` = `[(40,4),(96,1),(152,1),(208,1),(248,1)]`,
domain ending at the first wall has phase 4; all charges sum to
`4+4 = 0 mod 8`.  Interface species: `I4` charge 4 (1 copy), `I1` charge 1
(4 copies).  Interface window `W = 10` for the reported inventory.

**Exact results (proved / independently reproduced):**

- Initial row word SHA-256:
  `8a09d02c6a12964593132c17f09ad3a3e363159f908a50ad8e4eb066d09358c6`,
  matching the committed Round-12 `initial_configuration.initial_row_sha256`.
  `x_250` SHA-256:
  `9b6e6ef4268eb62be505992e1b605e4c8104391a93406d776eb733306c84751b`,
  matching Round-12 `recurrence_certificate.shifted_x0_sha256`.
- **Recurrence:** direct ring simulation to `T = 2500`; exact checks
  `X_{t+250} = shift_238(X_t)` for `t = 0..2250`: **2251 checks, 720,320 cell
  comparisons, 0 failures**.  The 250 cycle rows have **250 distinct canonical
  spatial classes**.
- **Interfaces:** at `t=0` the window-10 detector yields 5 clusters with
  cyclic charges `[4,1,1,1,1]`, species multiset `{I1:4, I4:1}`.
- **Recurrent interactions:** the window-10 cluster count is 5 at 186 of 250
  free times and dips to 3–4 during **4 interaction episodes**:
  `[36,51], [81,96], [126,141], [157,172]` (4 per 250-step block).  The
  committed Round-12 event onsets `[42,87,132,163]` lie inside these four
  episodes in order.  At all 8 episode endpoints (`episode_start-1` and
  `episode_end+1`) the detector returns 5 clusters with multiset
  `{I1:4, I4:1}`: every observed interaction is elastic 2->2 in the declared
  member vocabulary.

**Interpretation (bounded):** this is a spatially realized organization
candidate whose members persist and participate in recurrent internal
interactions with a closed reaction vocabulary `{I1,I4}`.  The window detector
is a declared observable; rows inside an interaction window are not pure
piecewise-phase at the window scale.

## 4. Perturbation / repair (exact, bounded)

Baseline cycle = the 250 canonical cycle rows; `state_map` contains all
`250 * 320 = 80,000` shifted cycle states (each state maps to a unique
`(u, s)`).

**Single-cell flips (all 320 cells, direct ring simulation, horizon 2500):**

| cell | t_restore | baseline u | shift s | time offset | mismatch counts by t | class |
|---:|---:|---:|---:|---:|---|---|
| 39 | 2 | 2 | 0 | 0 | `[1,3,0]` | exact same-time rejoin |
| 41 | 4 | 4 | 0 | 0 | `[1,1,1,3,0]` | exact same-time rejoin |
| 43 | 1 | 4 | 1 | +3 | `[3,0]` | gauge rejoin (same cycle) |

- **3 / 320** single-cell flips restore: 2 exact dynamic rejoins and 1 gauge
  dynamic rejoin; **317 / 320** do not restore to the cycle within horizon
  2500.  No single-cell flip is an initial gauge-equivalent cycle state
  (`initial_gauge_count = 0`).  All 3 restoring cells lie in the
  alignment-slack neighbourhood `{37..43}` of the `I4` wall at cut 40; **0**
  restore within ±3 of any of the four `I1` wall cuts `{96,152,208,248}`.
- Because the radius-one map commutes with shifts and is deterministic, a
  rejoin `(u, s)` implies the entire future is the same shifted/time-offset
  cycle.

**Region flips (18 declared `(start, length)` cases: starts
`[38,39,40,41,42,80,120,200,300]`, lengths `[2,3]`, horizon 1000):**

- **3 / 18** restore:
  `(39,3)` at `t=5` to `(u=2, s=319)` gauge (`dt=-3`, dynamic rejoin);
  `(41,2)` is already `shift_1(cycle[3])` at `t=0` (initial gauge-equivalent
  representative, no defect);
  `(42,2)` at `t=4` to `(u=4, s=0)` exact same-time rejoin.
- Thus 1 initial gauge case, 2 dynamic restorations (1 exact, 1 gauge);
  15 / 18 do not restore within the cap.

**Honest reading:** the organization has localized transient-defect erasure at
the 3 alignment-slack cells next to the `I4` wall (`t = 1..4`), but **no robust
repair**: no domain-interior or `I1`-wall single-cell perturbation restores,
and 15/18 region damage cases and 317/320 single-cell cases fail to restore
within caps.  This is a weak gauge/alignment repair phenomenon, not
self-maintenance against arbitrary damage.

## 5. Resource recruitment (exact, bounded)

**Exogenous droplet charge scan** (insert charge `q in 1..7` at pos 280, length
8, into the 5-wall organization; canonical cycle horizon 1500):

| q | walls inserted | cycle found | period | shift |
|---:|---|---|---:|---:|
| 1 | I1 + I7 | no cycle within 1500 | – | – |
| 2 | I2 + I6 | no cycle within 1500 | – | – |
| 3 | I3 + I5 | no cycle within 1500 | – | – |
| 4 | I4 + I4 | **cycle from t=0** | **252** | **240** |
| 5 | I5 + I3 | no cycle within 1500 | – | – |
| 6 | I6 + I2 | no cycle within 1500 | – | – |
| 7 | I7 + I1 | no cycle within 1500 | – | – |

Only `q = 4` is absorbed.  Structural condition: the two inserted walls have
charges `(q, -q mod 8)`; both charges lie in the declared member species
vocabulary `{1, 4}` **iff `q = 4`** (`4` is the unique self-inverse charge in
`{1,4}`).  For `q = 5` the window-8 detector transiently sees 8 clusters at
`t = 20, 60` but the trajectory does not enter a cycle within 1500, so this is
not sustained recruitment.

**Recruited 7-interface organization (q=4, pos 280, length 8):**

- Initial row SHA-256:
  `a045fa474eeedf4ee7e1fe0638ca279b500ba2fc1e32ac4445b7a7dc06f4fd67`;
  initial window-8 inventory 7 clusters, cyclic charges `[4,1,1,1,1,4,4]`,
  species `{I1:4, I4:3}`.
- Exact recurrence `X_{t+252} = shift_240(X_t)`: **253 checks, 80,960 cell
  comparisons, 0 failures**; 252 distinct canonical classes.
- Window-10 cycle scan: 108 times have 7 clusters, all with multiset
  `{I1:4, I4:3}`; the cyclic charge order takes **3 distinct arrangements**
  (counts 53, 48, 7), i.e. the `I4` walls overtake `I1` walls repeatedly:
  recurrent internal interactions continue in the enlarged organization.

**Iterated recruitment** (insert a further q=4 droplet of length 8 at declared
positions 100 and 20 into the 7-wall row): both give a **9-interface** cycle
from `t=0` with **period 254, shift 242** (255 recurrence checks, 81,600 cell
comparisons, 0 failures; 254 canonical classes; initial cyclic charges have
`{I1:4, I4:5}`).

**Position/length robustness** (q=4 on 5-wall organization; positions
`[100,280,300]`, lengths `[4,8,12]`): lengths 8 and 12 are absorbed for all
three positions (cycle period 252, shift 240); length 4 gives no cycle within
1500 for all three positions.

Summary of declared recruitment sequence: interface count
`5 -> 7 -> 9`, cycle period `250 -> 252 -> 254`, shift `238 -> 240 -> 242`
(exact for these declared steps only, not extrapolated).

## 6. Reproduction obstruction (bounded + exact reaction conservation)

- Declared reactions observed in the organization: `I4 + I1 -> I1 + I4`
  (elastic pass-through, 2->2, charge `5 -> 5 mod 8`, count-preserving).
- Algebraic closure of members under these reactions: `{I1, I4}` stable with
  zero new rounds.
- Free-time member multisets are invariant along each certified cycle:
  186/250 free base states have `{I1:4, I4:1}`; 108/108 count-7 recruited
  cycle states have `{I1:4, I4:3}`; all 8 base episode endpoints preserve
  `{I1:4, I4:1}`.  No count-increasing reaction is observed.
- Bounded self-reproduction search within caps (320 single-cell flips at
  horizon 2500; 7 droplet charges at horizon 1500; 9 position/length cases):
  the maximum persistent member count observed is 9, and every count increase
  (`5 -> 7 -> 9`) is produced by **exogenous q=4 droplet insertion**, not by a
  self-contained trajectory.  `two_copy_organization_found = false`,
  `count_increasing_reaction_observed = false`,
  `self_produced_heritable_variation_found = false`.
- **Obstruction statement:** within the declared vocabulary `{I1,I4}` with the
  observed 2->2 elastic reaction, member counts are conserved under reactions;
  no bounded self-produced offspring with heritable variation was found.  This
  is a bounded obstruction and an exact statement for the declared reaction
  set, not a universal impossibility theorem for arbitrary CA organizations.

## 7. Algebraic closure and predicate separation

**Synthetic closure demos:**

- `ground`: seeds `{A,B}`, reaction `A+B -> A+B`: stabilized with 0 new
  species rounds, closure `{A,B}`.
- `two_step`: seeds `{A,B}`, reactions `A+B -> C`, `C+C -> D`: closure
  `{A,B,C,D}` after 2 non-empty strict rounds, then stable.
- `unbounded_cap`: unary doubling `x -> xx`: one new species per round for all
  6 declared rounds (`cap_truncated = true`), separating cap truncation from a
  fixed point.

**Predicate table** (`algebraic_member`, `dynamically_realized`,
`organizational_maintenance`; full component breakdown is machine-readable in
`results.json["predicate_separation"]["rows"]`):

| id | alg | dyn | org | note |
|---|---|---|---|---|
| `rule54_org_5wall` | T | T | T | certified 5-interface organization; repair 3/320 (gauge slack) + recruitment q=4 |
| `rule54_recruited_org_7wall` | T | T | T | certified 7-interface cycle; can recruit further q=4 to 9 interfaces |
| `rule54_isolated_i4_droplet` | T | T | F | persistent two-wall I4 bound pair, no distinct-species reaction / maintenance operation |
| `rule54_pure_ether_background` | F | T | F | pure-shift background orbit, no interfaces/reactions |
| `rule54_i4_from_i1_only_grammar` | F | T | F | I4 excluded by seed-{I1} grammar but dynamically realized |
| `synthetic_grammar_D` | T | F | F | algebraic-only product of synthetic grammar, no declared CA realization |
| `synthetic_unrealized_nonmember_Z` | F | F | F | outside algebra and unrealized |

Observed triples: `(F,F,F)`, `(F,T,F)`, `(T,F,F)`, `(T,T,F)`, `(T,T,T)`.
Checks confirm: organizational implies dynamical; algebraic-only witness;
dynamical-without-algebraic witness; dynamical-without-organizational witness;
algebraic-and-dynamical-without-organizational witness; organizational witness
exists.  Thus algebraic closure membership, dynamical realization and
organizational maintenance are pairwise separated by explicit exact/synthetic
counterexamples.

## 8. Bounded structured background/droplet search

Declared caps: rules = `[110,54,184,22,45,170,204]` (primary) +
`[0,255,30,90]` (controls); automatic pure-shift backgrounds with
`p <= 8`, capped at 12 per rule sorted by `(p, word)`; named backgrounds
`(110, 00010011011111)` and `(54, 00010111)` added; rings `N = p*m` with
`m in {2,3,4}`, `4 <= N <= 32`; seeds = pure background + single phase droplet
(`q in {1,2,4,p-1} intersect [1,p-1]` at cut `N//4`, length `min(N//2, max(2,p))`);
horizon 300; exact canonical-translation cycle classification.

**Totals:** 107 backgrounds, 1092 seeds: 546 `shift_fixed_point`
(`F(x)` is a shift of `x`, i.e. pure-shift background on that ring), 458
`nontranslational_cycle` candidates (canonical period >= 2), 88 `cap_no_cycle`.

| rule | backgrounds | seeds | shift_fixed | nontranslational | cap_no_cycle |
|---:|---:|---:|---:|---:|---:|
| 110 | 13 | 159 | 35 | 123 | 1 |
| 54 | 12 | 154 | 50 | 104 | 0 |
| 184 | 12 | 92 | 92 | 0 | 0 |
| 22 | 12 | 136 | 82 | 54 | 0 |
| 45 | 12 | 144 | 36 | 36 | 72 |
| 170 | 12 | 92 | 92 | 0 | 0 |
| 204 | 12 | 92 | 92 | 0 | 0 |
| 0 | 1 | 1 | 1 | 0 | 0 |
| 255 | 1 | 1 | 1 | 0 | 0 |
| 30 | 8 | 73 | 25 | 33 | 15 |
| 90 | 12 | 148 | 40 | 108 | 0 |

`nontranslational_cycle` is a coarse canonical-cycle property that includes
small-ring artifacts; it is a candidate-discovery scan, not an organization
classification.  The concrete organization claim rests on the separately
certified Rule-54 witnesses.  Rules 184/170/204 show zero nontranslational
cycles on all declared seeds; Rules 0/255 show one shift-fixed seed each.

**Low-cap vacuity run** (`horizon = 1`, same rules/backgrounds/seeds): 107
backgrounds, 1092 seeds, 460 shift-fixed, **0 nontranslational cycles**, 632
cap-no-cycle.  This explicitly demonstrates that a zero-hit bounded search is
vacuous and is not evidence of absence.

## 9. Negative controls

- **Small-ring exhaustive census** (all `2^N` states, exact functional graph;
  cycles classified as fixed/translation/nontranslational):

| rule | N=8 (cycles, fixed, transl, nontransl) | N=10 | N=12 | max cycle |
|---:|---|---|---|---:|
| 110 | 6,1,3,2 | 15,1,0,14 | 11,1,2,8 | 25 |
| 54 | 15,1,4,10 | 18,1,0,17 | 33,1,2,30 | 30 |
| 184 | 15,2,13,0 | 29,2,27,0 | 61,2,59,0 | 12 |
| 22 | 13,3,2,8 | 28,3,0,25 | 23,3,2,18 | 6 |
| 45 | 7,0,2,5 | 9,0,0,9 | 33,3,1,29 | 430 |
| 170 | 36,2,34,0 | 108,2,106,0 | 352,2,350,0 | 12 |
| 204 | 256,256,0,0 | 1024,1024,0,0 | 4096,4096,0,0 | 1 |
| 0 | 1,1,0,0 | 1,1,0,0 | 1,1,0,0 | 1 |
| 255 | 1,1,0,0 | 1,1,0,0 | 1,1,0,0 | 1 |
| 30 | 5,3,0,2 | 6,3,1,2 | 12,3,4,5 | 102 |
| 90 | 1,1,0,0 | 46,1,0,45 | 70,4,6,60 | 6 |

  Rules 0/255 are single fixed-point cycles at every declared size; 184/170/204
  have zero nontranslational cycles; 90 is additive with ring-size-dependent
  cycles; these cannot be read as self-maintaining organizations.
- **Rule 30 spread control:** single seed at cell 60 on an open width-160 line
  with zero padding, exit radii `t = 0..30`: span exactly `2t+1` at every
  `t` (31/31 checks) — spreading, no localized bound structure.
- **Rule 90 additive control:** single seed at cell 45 on width 90, `t = 0..32`:
  nonzero cell count equals `2^{popcount_2(t)}` at every `t` (33/33 checks,
  Lucas formula) — additive fractal spread.
- **Rule 0 / 255 absorption:** any 16-cell state maps to all-zero (Rule 0) or
  all-one (Rule 255) in one step exactly.

## 10. Internal checks

`results.json["checks"]` contains 41 exact Boolean checks; 0 failures.
`manifest.json` records `results_sha256`, `results_bytes`, all 42 declared
parameters/caps and `source_sha256` for the lane's core, driver, notes, claims
and test.

## 11. Limitations and open risks

- All bounded scans are exact only for the declared rules, seeds, windows,
  horizons and ring sizes; no asymptotic or non-existence claim is made beyond
  those caps.
- The interface detector is a declared window detector; rows inside interaction
  windows are not pure piecewise-phase at the window scale, and small-ring
  cycles in the structured search are coarse candidates only.
- Restoration counts distinguish exact dynamic rejoins (2/320 single-cell),
  gauge dynamic rejoins (1/320) and region initial gauge-equivalence (1/18);
  robust repair is **not** established.  The 3 restoring cells are in the I4
  alignment-slack neighbourhood.
- Recruitment is exogenous and selective (`q=4` only, because `{1,4}` is the
  declared species vocabulary and `4` is self-inverse mod 8); it is not
  self-reproduction.  Iterated growth `5 -> 7 -> 9` is demonstrated only for
  the declared insertion positions/lengths.
- The reproduction obstruction is bounded plus exact for the declared
  reaction vocabulary; other Rule-54 species or larger radii/backgrounds may
  behave differently and are outside these caps.
- No biological-agency, actual-life, physical-constant, completed-theory or
  universal-computation claim is made.  "Organization", "maintenance",
  "repair", "recruitment" and "reproduction" are operational terms under the
  declared finite definitions and caps.

## 12. Next step (conjectural / open)

Find a Rule-54 (or panel) organization with a certified domain-interior
perturbation-restoration basin (not just I4 alignment slack) and a
self-contained count-increasing reaction, or prove an obstruction under a
stated wider reaction vocabulary/background family; alternatively test whether
the `5 -> 7 -> 9` recruitment sequence has a closed-form periodic family beyond
the declared ring-320 inserts.
