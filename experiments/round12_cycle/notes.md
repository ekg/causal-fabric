# Lane `round12-cycle` — certified periodic collision schedule (Rule 54, p=8 domain-phase interfaces)

Status labels: **proved** (exact finite certificate / direct check + induction
under declared hypotheses), **independently reproduced**, **numerically
supported**, **conjectural**, **refuted**. All arithmetic is exact
integer/Boolean plus SHA-256 over deterministic ASCII. Bounded caps are declared;
no floating point, no randomness, no wall-clock dependence.

## 0. What this lane establishes

The Round-12 sustained-interacting task requires a declared trajectory whose
event-driven evolution has a **non-trivial periodic/recurrent collision
schedule** (>=2 collisions per recurrence block; explicitly not a finite prelude
followed by a collision-free tail), predicted event-driven to T>=10^4-10^5
using only discovered kinematics/certified lookups, directly verified on a
declared microscopic prefix, with an exact recurrence/induction certificate and
exact event/cost counts.

This lane satisfies that requirement with an exact certificate:

- **Universe:** Rule 54 on ring `N = 320` cells, background `00010111`
  (`p=8`, raw shift `s=5`, signed `s=-3`, temporal period `L=8`).
- **Ontology:** sharp vacuum-phase domain walls (interfaces) between adjacent
  vacuum phases `phi in Z_8`. Two interface species occur:
  - `I1`: charge `+1`, `(q,e) = (3,-1)`, lab velocity `-1/3`, zero-width shape;
  - `I4`: charge `+4`, `(q,e) = (2,+2)`, lab velocity `+1`, zero-width shape.
- **Configuration:** five walls on the ring: four `I1` and one `I4` at initial
  cuts `[40, 96, 152, 208, 248]` with domain phases `[0,1,2,3,4]` starting at
  those cuts (cell 0 lies in the wrap domain phase 4). Total charge
  `4*1 + 4 = 8 = 0 mod 8`.
- **Collision schedule:** exactly **four** certified elastic `I4+I1` collisions
  per **250-step recurrence block**, at onsets `t = 42, 87, 132, 163`
  (positions `x* = 82, 124, 166, 194`), each with a 5-step interaction window
  `[t_onset, t_onset+4]` and free evolution resuming at `t_onset+5`.
- **Recurrence:** `X_{t+250} = shift_238(X_t)` (equivalently spatial shift
  `-82 mod 320`) verified directly at `t=250` and over the whole direct prefix
  `t=0..2500` (2,251 consecutive checks, 0 failures); radius-one CA
  shift-commutation plus determinism gives the induction for all `t>=0`.
- **Event-driven prediction:** the predictor uses only the certified free
  interface kinematics, the certified pair-collision lookup trace, and the
  proven recurrence; it performs **0 predictor lattice steps** and reaches
  `T = 100000` (1,600 collision events).
- **Direct microscopic verification:** base block `0..249` (250 rows, 0
  mismatches); prefix `0..2500` (2,501 rows, 0 mismatches); direct spot checks
  at `t = 25000, 50000, 75000, 100000` (0 mismatches); all direct rows are
  produced by radius-one ring updates only for verification.

The previous Round-12 `round12_sustained` lane's explicit obstructions remain
valid **for its declared constructions**: (i) the committed 544-entry Rule-110
table has at most one outgoing species per resolved collision (so finite-ring
collisions are bounded and end in a collision-free tail), and (ii) the Rule-54
8-species temporal-cycle ether `0001/1011/0100/1110` has 36 entries whose
collisions never increase a regenerating particle count (one prelude collision
`S12+L->L+R+R` followed by collision-free separation). This lane uses a
different declared Rule-54 background/ontology (`p=8` vacuum-phase domain
interfaces), where `I4+I1 -> I1+I4` is an exact charge-conserving elastic 2->2
pass-through (`5 -> 5 mod 8`) that recurs indefinitely. No claim is made that
this is the unique or asymptotically universal periodic collision system.

## 1. Conventions and exact primitives

- ECA rule `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`; rule `R=54`.
- Ring: cell `i` is bit `i`, cell 0 leftmost, neighbours `i-1, i+1 mod N`
  (`ring_step`); line with vacuum boundary phases uses exact padding bits
  (`line_step`).
- Background word `w = 00010111` (`p=8`), primitive; `F_54(w) = shift_5(w) =
  shift_{-3}(w)`, temporal period `L = p/gcd(p,s) = 8`.
- Phase `r in Z_8` pattern `phase_r[i] = w[(i-r) mod 8]`;
  `F_54^t(phase_r) = phase_{r + s*t mod 8}`. A row is a piecewise composition
  of phase patterns across cuts `cut_j`: cells after a wall with charge `Q`
  have phase `phi_right = phi_left + Q mod 8`.
- Interface species (from the declared Rule-13 closure-chemistry registry and
  independently re-verified here): `I1 = (charge 1, q 3, e -1)`,
  `I4 = (charge 4, q 2, e +2)`, both zero-width sharp walls (empty shape
  cycle).
- `shift_sh(row)[i] = row[(i-sh) mod N]`.

## 2. Free interface kinematics (certified)

`derive_free_kinematics(cap=180)` simulates each single-interface line row on
`LINE_N = 512` cells with exact vacuum boundary phases through `t=0..180`, and
finds every exact sharp two-phase cut for the time-dependent phase pair.

- **I1 (charge +1, q=3, e=-1):** for initial cut `c0 = 8k + r` with valid
  residue `r in {0,1,2,3,5,6,7}` (residue 4 is not a valid sharp alignment),
  the exact cut set contains the upper endpoint

  `u(c0, t) = 8*k + V[r][t mod 3] - floor(t/3)`

  with the derived table `V`:
  `0: (0,0,-1)`, `1: (3,2,2)`, `2: (3,2,2)`, `3: (3,2,2)`,
  `5: (5,5,5)`, `6: (8,8,7)`, `7: (8,8,7)`.
  All 7 residues are verified at all 181 times: exact-set membership checks
  `7*181 = 1267`, 0 failures.
- **I4 (charge +4, q=2, e=+2):** for valid residues `r in {0,1,3,4,5,7}`, the
  center `c(t) = c0 + t` is always an exact cut; exact-set center membership
  checks `6*181 = 1086`, 0 failures. Total kinematics checks 2353, 0 failures.
- In the five-interface ring, the `I4` wall uses `c_I4(t) = 40 + t - 3*k4`
  and each `I1_i` wall uses `c_i(t) = left_phase_i + u(c_i0 - left_phase_i,
  t - 4*k_i)`, where `k4` counts completed `I4` collisions and `k_i` counts
  completed collisions of that `I1` (each collision applies the certified
  scattering offsets: `I4` position `-3`; `I1` time-offset `-4`, i.e.
  displacement `+4/3`).

## 3. Certified pair-collision lookup

At a collision of `I4` (left, charge 4) and `I1` (right, charge 1), the two
zero-width walls coincide at canonical cut `x*` and the local row is the
merged charge-5 two-phase configuration (left phase `phi_L`, right
`phi_L + 5 mod 8`). `pair_trace_for_rstar(4)` simulates the corresponding
canonical open-line collision from the merged cut at residue `r* = 4` (left
phase 0, right phase 5, line N=256) for the five interaction steps
`d=0..4`, and records the exact local bits at offsets `-12..+12` around the
cut (25 bits per step):

```
d=0: 0001011100011000101110001
d=1: ...
d=2: 1100010111111110001011100
...
```

(Exact strings in `data/results.json.pair_collision_lookup.trace_relative_bits`.)

- Outcome: `I4 + I1 -> I1 + I4`, kind `elastic_passthrough`, charge sum
  `5 -> 5 mod 8`.
- Window: `t_onset .. t_onset+4` (5 steps); free evolution resumes at
  `t_onset+5`. Onset is the first integer time at which the pre-collision free
  canonical cuts of `I4` and the approaching `I1` coincide.
- Scattering: `I4` position shift `-3` per collision; `I1` time offset `-4`
  per collision (displacement `+4/3` cells).
- Outgoing free-interface checks on the line at `d=5,6,7`: 3 checks, 0
  failures.

## 4. Event schedule, recurrence and induction

`solve_events(t_limit)` computes events from the free worldlines and counters
by arithmetic only (no lattice rows). In the base block it returns:

| event | t_onset | x* | I1 id | t_settle | free resumes |
|---|---|---|---|---|---|
| 1 | 42 | 82 | 1 | 46 | 47 |
| 2 | 87 | 124 | 2 | 91 | 92 |
| 3 | 132 | 166 | 3 | 136 | 137 |
| 4 | 163 | 194 | 4 | 167 | 168 |

Continuing the solver into the next block gives event 5 at `t_onset = 292`,
`x* = 0`, i.e. exactly `t_onset + 250` and `x* + 238 mod 320` — the event
schedule repeats as required by the row recurrence.

**Recurrence certificate.** Direct ring evolution gives
`X_{250} = shift_238(X_0)` (row SHA-256 equality; `shift_238 = shift_-82`).
Because Rule 54 on a ring is translation-invariant (`ring_step(shift_c(x)) =
shift_c(ring_step(x))`), induction on `t` yields
`X_{t+250} = shift_238(X_t)` for all `t >= 0`. Direct verification checks this
at every `t = 0..2250` (2,251 checks, 0 failures). Iterating,
`X_{t + 250 q} = shift_{238 q mod 320}(X_t)`.

Thus the 250-step base block, containing **4 collision events**, repeats
forever up to the uniform shift `+238`; the trajectory has a genuine periodic
collision schedule with 4 collisions per recurrence block (>=2), not a finite
prelude followed by a collision-free tail.

## 5. Event-driven prediction and direct verification

`predict_base_row(t, events, traces)` for `0 <= t < 250`:

- outside collision windows: builds the piecewise-phase row from free
  worldline cuts, completed collision counters and the phase rule
  (`right-of-I4` domain phase `s*t + k4 mod 8`, walking wall charges);
- inside a collision window: removes the colliding `I4` and `I1_i` walls,
  inserts one merged charge-5 wall at `x*`, anchors the wrap-domain phase
  `(4 + s*t) mod 8`, then overwrites the local `±12`-cell patch with the
  certified lookup trace bits for `d = t - t_onset`.

`predict_row(t)` for any `t >= 0` uses `divmod(t, 250) = (q,r)` and returns
`shift_{238 q mod 320}(predict_base_row(r))`. This path uses no lattice rows.

**Direct checks (results.json):**

- Base block `t=0..249`: 250/250 rows match direct ring CA (0 mismatches);
  direct and predicted series SHA-256 equal.
- Prefix `t=0..2500` (`T_verify=2500`): 2,501/2,501 rows match direct CA
  (0 mismatches); series hashes equal.
- Recurrence checks `t=0..2250`: 2,251/2,251 pass (0 failures).
- Direct spot evolution to `T=100000`: rows at `t=25000, 50000, 75000, 100000`
  all match the event-driven prediction (0 mismatches).
- Negative controls (all refuted): single-cell flip at cell 100 (first
  mismatch t=1, 2 cells); using pre-collision counters at t=47 (163 cells
  mismatch); using wrong pair trace `r*=5` at t=42 (13 cells mismatch); using
  wrong I1 collision counter at t=60 (1 cell mismatch); tampering recurrence
  shift `238 -> 237` rejected.

## 6. Exact cost accounting

- Hypothetical direct full-horizon simulation: `N*T = 320 * 100000 =
  32,000,000` cell-steps.
- Direct verification actually used: base block `320*250 = 80,000` cell-steps;
  prefix through `t=2500` `320*2501 = 800,320` cell-steps; direct spot
  evolution to `T=100000` `320*100000 = 32,000,000` cell-steps (full-horizon
  direct evolution is performed only to verify four spot rows; the prediction
  path itself uses 0 lattice steps).
- Event-driven prediction path: `0` lattice cell-steps; 1 certified collision
  lookup entry (5-step trace, 25-bit patch); 1,600 collision events in
  `[0, 100000)` = 4 events/block × 400 blocks; 2,000 interface-block advances
  (5 interfaces × 400 blocks); 400 recurrence shifts.
- Event/collision counts are exact integers: 4 collisions per 250-step block,
  1,600 collisions through `T=100000`.

## 7. Scope, relations and limitations

- All exact certificates are for the declared finite caps (`N=320`, base
  period 250, `T_verify=2500`, `T=100000`, kinematics cap 180, line N=512,
  pair line N=256, patch radius 12). Bounded checks do not prove asymptotic
  universality or uniqueness of periodic collision schedules.
- The construction is a genuine recurrent interacting schedule: collisions
  occur in every 250-step block at the four certified windows and are elastic
  charge-conserving `I4+I1 -> I1+I4` events; the trajectory is not a finite
  prelude plus collision-free tail.
- Earlier Round-12 obstructions remain preserved honestly: the Rule-110
  544-entry table has resolved collisions with `<=1` outgoing species, and the
  Rule-54 8-species temporal-cycle ether construction has exactly one prelude
  collision followed by free separation. Those results are not contradicted;
  this lane resolves the sustained requirement using a different declared
  Rule-54 interface ontology.
- No quantum/SR/physics, completed-theory, physical-constant, agency or
  biological-boundary claims are made.
