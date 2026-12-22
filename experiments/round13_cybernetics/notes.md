# Round-13 lane B2 (`cybernetics-chemistry`) — effective chemistry and Level-III cybernetic reach

Owner: `round13-cybernetics`.  Owned paths:
`experiments/round13_cybernetics/` and `tests/test_round13_cybernetics.py`.

Reproduce from the repository root:

```bash
python3 -m experiments.round13_cybernetics.run_all
python3 -m pytest -q tests/test_round13_cybernetics.py
```

`run_all` takes a few seconds and writes only this lane's `data/results.json`
and `manifest.json`.  All arithmetic is exact integer / Boolean / finite-set /
finite-state enumeration plus SHA-256.  No floating point, no random sampling
and no wall-clock dependence are used.  Every bounded finite check is reported
with its declared caps and is never presented as an asymptotic theorem.

## 1. Canonical conventions and inputs

- **ECA rule:** `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`, `R in 0..255`.
- **Ring/line:** cell `i` is bit `i`; ring neighbours `(i-1) mod N`,
  `(i+1) mod N`; open line cells `0..width-1` with declared constant padding;
  synchronous radius-one update.
- **Shift/background:** `shift_s(w)[i] = w[(i-s) mod p]` (pattern moves right
  for `s>0`); a pure-shift background `w` of minimal period `p` satisfies
  `F_R(w) = shift_s(w)` with temporal period `L = p/gcd(p,s)` and phase
  formula `F_R^t(w)[i] = w[(i - s t) mod p]`.  The Rule-110 ether
  `w = 00010011011111` (`p=14`, `s=10`, `L=7`) is taken from the committed
  Stage-A data and re-certified by our own `ca.pure_shift_certificate`.
- **Transducer:** finite Mealy machine `(Q, U, delta, lam)` with `n_in` input
  bits and `n_out` output bits; output trace on `z_1..z_m` from `q` is
  `[lam(q,z_1), lam(delta(q,z_1),z_2), ...]`.
- **Arithmetic/exactness:** exact integer/Boolean/set/function enumeration and
  SHA-256 only.  `unresolved`/`foreign` Stage-A rows are preserved and excluded
  from conservation statements rather than assigned outcomes.

Committed inputs read as **data only** (no cross-lane code imports); hashes and
byte sizes are re-computed at run time and recorded in
`data/results.json["stage_a_provenance"]["provenance"]`:

| source | sha256 | bytes |
|---|---|---:|
| `experiments/round13_closure_chemistry/data/results.json` | `9a68b88c09d4c6becc900b27fac5b82084e9367d31af1807f2f8d8e35183376c` | 2,137,043 |
| `experiments/round13_closure_theory/data/results.json` | `a05fd6dc6289457087aa2f3c02044f8095e0ab8ab3a4ae34ab936cf342b327d9` | 48,471 |
| `experiments/round13_refdom_discovery/data/results.json` | `545fc6534e8b793a6e5417194ba653083138ee0294dc7be4163843fb1499b8cb` | 460,944 |
| `experiments/round13_topo_charges/data/results.json` | `36589dab8cd531ca702fa72d5fe16ac0f3318d84b0ddfcafc9fec98a72517342` | 92,749 |
| `experiments/round13_intrinsic_id/data/results.json` | `aa198d12c931ab1786cd854054b2755899f2299d9281806c8a9ff487750df770` | 166,213 |
| `experiments/round11_intrinsic_boundaries/data/results.json` | `e59794a8ad3245ee50600638fadff20e40737819518ec5549b22570edf3bc936` | 279,839 |
| `experiments/round11_conserved/data/results.json` | `092943312117ab09367a2f944d2fd83a8fd2a7974466a2d247dee886dfa4c948` | 897,379 |

## 2. Three-level programme: operational definitions

The formal definitions are machine-readable in
`results.json["three_level_programme"]`.  Each notion below is operational and
decidable on a declared finite object; no biological or agency meaning is
attached to any term.

### Level I — effective physics
Vacuum phases/domains, phase interfaces/domain walls and morphisms
`A --p--> B`, with the declared pure-shift phase formula and exact CA
simulation.  This lane only consumes Stage-A definitions and re-certifies the
Rule-110 ether phase formula and interface charges used as inputs.

### Level II — effective chemistry
For a finite species vocabulary `V` with declared metadata and a partial
reaction relation `R` on input multisets to output multisets:

- **Species / composite:** products of resolved reactions; species with
  `origin == "seed"` are elementary, others are composites.
- **Reaction network:** the relation induced by all resolved experiments
  (`multiset(incoming_ids) -> multiset(outgoing_ids)`).
- **Generative grammar vs species count:** `grammar_size = |elementary| +
  |distinct productive reaction rules|` reported separately from `|V|`.
- **Stable aggregate / bound state:** a localized defect with bounded comoving
  window and an exact all-time persistence certificate (Section 4.1).
- **Catalysis / templating:** a reaction is *catalytic in* `a` if `a` appears
  in both input and output multisets; *autocatalytic in* `a` if the output
  multiplicity exceeds the input multiplicity; *catalytic synthesis* if a
  retained input species coexists with an output species absent from the input.
- **Self-sustaining core:** the greatest subset `S subset V` such that every
  `x in S` has a resolved producing rule all of whose reactant species lie in
  `S`; computed by exact iterative pruning from `V`.
- **Coarse template-class transition:** declared observable equivalence class
  `(kind, charge, q, e)`; a reaction is counted when a distinct input/output
  pair shares the class.  Explicitly an observable analogue, not object
  identity.
- **Closure fixed point:** `P_{n+1} = P_n U Products(P_n,P_n)`.  Reaching
  `P_n == P_{n+1}` under an untruncated operator certifies global closure of
  that operator; a width-truncated fixed point does not (Section 3.1).

### Level III — cybernetics
All decisions are exact over finite state spaces / finite input words:

- **Sensor channel** for input port `p`: exists `q in S`, inputs `u, u'`
  differing only at `p` and a finite common continuation `w` with different
  output traces from `(q, u w)` and `(q, u' w)`; decided by BFS in the
  state-pair graph.  `differ_step` is the 0-indexed output position of the
  first difference (`0` immediate, `>=1` delayed).
- **Actuator / state-controlled output port** `p`: output bit depends on state;
  input-dependent but not state-dependent is `feedthrough`; otherwise
  `constant`.
- **Memory beyond immediate I/O:** `q_io` = distinct one-step input->output
  signatures, `q_eventual` = exact Mealy behavioural classes; hidden memory
  iff `q_eventual > q_io`.
- **Environmental dependency** of a declared accepting mode `A` under
  background input `b`: forward invariance of `A`, per-port single-bit
  perturbations, and minimum Hamming weight of an input perturbation pushing
  some state in `A` out of `A`.
- **Regulation/maintenance under perturbations:** deterministic policy
  `pi: observed readout -> actuator input`; valid iff `A` is forward invariant
  and every declared state enters `A` within `k_enter` closed-loop steps.
  Exhaustive search over the declared policy space.
- **Self-modification:** an internally triggered change of the program index in
  a declared finite program-indexed machine with no external program port.
- **Self-reproduction / copying:** CA: two separated copies of a declared
  object in the evolved row; reaction model: a rule/chain strictly increasing
  the multiplicity of a declared species.

## 3. Level-II exact results

### 3.1 Abstract closure / grammar demonstrations (`chemistry.py`)

- **Finite ground table:** `{a,b}` elementary, rules `(a,b)->c`, `(c,a)->c`,
  `(a,a)->b`; closure `{a,b,c}` in **1 strict round** (2 iterations including
  the confirming fixed-point round).  Grammar size 5 (2 elementary + 3 rules).
- **Constant finite schema with unbounded species:** unary concatenation
  `(x,y) -> x+y` with elementary `{1}` and constant grammar size 2 has, after
  `r` rounds (`r=0..6`), exactly `2^r` species and maximum width `2^r`
  (`1,2,4,8,16,32,64`), so the species count is unbounded while the grammar is
  finite.  A width-2 truncation reaches `{1,2}` at round 1 and stays fixed
  while the untruncated next round adds `{3,4}`: a truncated fixed point is
  **not** a global closure certificate.
- **Exhaustive finite-check:** all `16` total single-valued grammars on `n=2`
  species and all `4` starts (`64` orbits): `0` failures of fixed-point
  stabilization within `n - |P_0|` rounds and of least-fixed-point
  identification (`max_rounds_by_start_size = {0:0, 1:1, 2:0}`).
- **Tightness:** chain grammar `(s_i,s_i) -> s_{i+1}` reaches exactly `n-1`
  strict rounds for `n=4` (`3`) and `n=8` (`7`).

### 3.2 Committed Rule-110 reaction network (`stage_a.py` + `chemistry.py`)

Fresh exact recomputation from the committed Stage-A experiment records
(`1757` experiments; hash above), no Stage-A code imported:

- **Outcome classes:** `domain_interface 832`, `unresolved 499`,
  `emergent_known 408`, `annihilation 13`, `composite_bound 4`,
  `emergent_new 1`; resolved rows `1258`, unresolved/foreign `499`.
- **Reaction relation:** `256` distinct multiset rules on `44` species
  (`19` elementary + `25` composite; `11` molecules + `33` interfaces).  The
  relation is **not deterministic**: `10` distinct incoming multisets map to
  more than one output multiset (first 5 recorded as witnesses).
- **Catalysis / templating:** `42` resolved reactions retain an input species;
  `4` are autocatalytic (the two Stage-A multiplication patterns repeated in
  rounds 1 and 2); `40` are catalytic synthesis (retained species plus a new
  product); `412` reactions contain a declared coarse template-class
  transition.
- **Charge balance (resolved rows only):** `1258/1258` checks satisfy
  `incoming_charge_sum == outgoing_charge_sum (mod 14)`, `0` failures.  The
  `499` unresolved/foreign rows are **not** claimed conserved (`133` of them
  have unequal recorded charge sums); they are reported separately and
  excluded.
- **Self-sustaining core:** exact iterative pruning from all `44` species
  takes `7` iterations and leaves a `21`-species core (`20` interfaces +
  `1` molecule), with `108` internal product-closed rules and **0 product
  leaks**; `6` of the `19` elementary species are never produced by any
  resolved reaction (so the core is a proper subset of the vocabulary).
- **Grammar vs molecule count** (Stage-A): `grammar_size 150 = 19 elementary
  + 131 distinct productive reaction rules`, species total `44`.

### 3.3 Panel chemistry classification (linked to Stage-A data)

The classifier is deterministic and operational (criteria recorded in
`results.json["level2_chemistry"]["panel_classification"]`):

1. `elementary == 0` -> `vacuum_no_species`;
2. productive rules `== 0` -> `ballistic_no_reaction`;
3. Stage-A `weak_fixed_point` flag -> `weak_partial_fixed_point`;
4. `growing_species_repeated_rounds` or `product_cap_truncated_final_round` ->
   `open_growing_combinatorial`;
5. `finite_closure_strong` -> `strong_finite_closure`.

| rule | our class | elementary | total | rules | grammar | round new species | final unresolved |
|---:|---|---:|---:|---:|---:|---|---|
| 110 | open_growing_combinatorial | 19 | 44 | 131 | 150 | `[13, 11, 1]` | `232/900` |
| 54 | weak_partial_fixed_point | 10 | 11 | 4 | 14 | `[1, 0]` | `17/28` |
| 184 | ballistic_no_reaction | 61 | 61 | 0 | 61 | `[]` | — |
| 170 | ballistic_no_reaction | 16 | 16 | 0 | 16 | `[]` | — |
| 204 | ballistic_no_reaction | 16 | 16 | 0 | 16 | `[]` | — |
| 0, 8, 22, 30, 45, 90, 255 | vacuum_no_species | 0 | 0 | 0 | 0 | `[]` | — |

Class counts: `vacuum_no_species 7`, `ballistic_no_reaction 3`,
`weak_partial_fixed_point 1`, `open_growing_combinatorial 1`.  Our class labels
mapped through the declared table agree with the Stage-A
`primary_class_finite_round_observed` on **12/12** panel entries.  All numbers
are exact observations inside the committed Stage-A caps; Rule 110's final
round is cap-truncated at `900/1047` proposals, so the open class is not a
global fixed point.

## 4. Level-III exact results

### 4.1 Persistent localized modes: all-time induction certificates

**Theorem (localized rigid-defect induction; proved for the declared model).**
Let `w` be a pure-shift background of period `p` and shift `s`, `D0` a compact
defect support at `t0`, with claimed closed form
`X_{t0+q n}[i] = B_{t0+q n}[i] XOR 1[i - d n in D0]` for all `n >= 0`.  In
coordinates relative to the shifted support `D0 + d n`, the local
configuration depends only on the relative background phase
`r_n = (s(t0 + q n) - d n) mod p = r_0 + n (s q - d) mod p`, which is
periodic with period `P = p / gcd(p, s q - d)`.  If for one representative of
each of the `P` residue classes the exact `q`-step transition on a window with
margin `2q` around the support (using exact background boundary values)
reproduces the next block configuration, then the closed form holds for all
`n >= 0` by induction.  Exact certificate output: `rule110_glider`,
`rule184_car`.

- **Rule-110 glider (`r110_glider_a`):** `w = 00010011011111`, `p=14`, `s=10`,
  `t0=0`, `D0 = {152,154,155}`, `(q,d) = (3,2)`.  Relative-phase delta
  `s q - d = 28 = 0 mod 14`, so `P = 1` residue class; window `[146,161]`
  width 16, `16` exact cell comparisons, `0` mismatches.  Direct exact CA
  simulation on window width `600` up to `T=90` matches the closed form at all
  `31` block times (`18,600` cell comparisons, `0` mismatches); hull widths
  cycle `4,5,7`, defect counts `3,3,5`.
- **Rule-184 car:** zero background `w="0"` (`p=1`, `s=0`), `D0={20}`,
  `(q,d)=(1,1)`; `P=1`, window `[18,22]` width 5, `5` comparisons, `0`
  mismatches.  Direct simulation `T=60` matches at all `61` block times
  (`9,760` cell comparisons, `0` mismatches).
- **Negative control — Rule-30 spread:** single `1` at cell 60 on zero
  background, `T=30`: defect spans are exactly `2t+1` for all `t=0..30`
  (`1,3,...,61`); a bounded rigid scan over `q <= 6`, `|d| <= 6`
  (`2,731` checks) finds **no** rigid recurrence.  No localized bound mode is
  detected inside the caps.
- **Domain-wall pair on a ring (`rule184_alternating_domain_wall`):** ring 80,
  background `01` (`p=2`, `s=1`, `L=2`), interval `[30,40)` in the opposite
  phase.  Exact direct simulation verifies the two-domain piecewise form
  `a(t)=30-t`, `b(t)=40+t` on `20/20` steps `t=0..19`; the particle count is
  `40` on every checked step (`t=0..45`).  The finite-ring state space gives an
  exact eventual cycle: transient length `35`, cycle length `2` (pure
  alternating background of 40 ones), i.e. the ballistic walls wrap and
  annihilate on this ring.  This is a finite-state recurrence certificate,
  not an infinite-line persistence claim for the pair.
- **Separating composite (Stage-A data):** the committed Rule-110 ring-1120
  shifted-ether witness has charges `8` and `6` summing to `0 mod 14`,
  velocities `-1/2` and `2/3`, defect counts `11,67,123,179,235,291` at
  `t=0,84,168,252,336,420`, and inner-domain growth `19 -> 117 -> 509`; a
  separating pair, not a bound aggregate.  Parsed as data with hash recorded.

### 4.2 Single-bit perturbation scans (bounded finite evidence, `caps` declared)

- **Rule-110 glider:** flip cells `150..157` at `t=0`, simulate to `T=60`,
  declared mode width cap `7`: outcomes `7 spreading, 1 annihilates
  (cell 157, final defect count 0), 0 identical trajectory`, i.e. **0/8**
  single-bit perturbations restore the original glider.
- **Rule-184 car:** flip cells `17..23` at `t=0`, simulate to `T=60`, declared
  mode width cap `6`: `1 annihilates (cell 20, the car itself), 6 bounded_other
  (two particles with constant separation; span 3-4), 0 restore the single
  particle mode`.  Particle-number conservation forbids a single flip from
  producing another single-car orbit with the same particle count other than
  the unperturbed one.
- Honest reading: the modes are persistent **without** perturbation; they are
  not autonomously error-correcting under single-bit lattice perturbations.
  The scans are bounded over declared cells/horizons and do not prove absence
  of error-correcting structures elsewhere.

### 4.3 Sensing, actuation, memory, regulation

**Canonical Round-9 controls (independently reproduced with own code):**

| machine | sensor `a` | actuator `y` | memory |
|---|---|---|---|
| `feedthrough` | immediate (`differ_step 0`) | `feedthrough` | none (`q_io=q_eventual=1`) |
| `delay2_memory` | delayed `differ_step 2` | `state_controlled` | hidden memory (`q_io=2`, `q_eventual=4`, excess 1 bit; finite-horizon classes `2,4,4`) |
| `latch_accumulator` | delayed `differ_step 1` | `state_controlled` | none (`q_io=q_eventual=2`) |

**Declared 2-cell Rule-184 block transducer:** states = block word
`(cell0, cell1)`; two input ports = left/right boundary neighbour bits; Moore
readout = current block word; accepting mode `A = {01, 10}` ("exactly one car
in the block").

- **Sensing/actuation:** both input ports are sensors (`differ_step 1`);
  both output ports are `state_controlled`; `q_io = q_eventual = 4`, no hidden
  memory (`finite_horizon_classes 4,4,4`).
- **Environment dependency under background input `0`:**
  `A` is **not** invariant: witness state `10 -> 00`; min perturbation Hamming
  weight `0` (the zero input itself pushes out).  Single-port flips `u=1`
  (left) and `u=2` (right) do not push any state of `A` out of `A`; only the
  unperturbed zero-background evolution leaves `A`.
- **Open-loop constant inputs (no sensing):** `u=0` fails; `u=2` preserves `A`
  but leaves `00,11` stuck; `u=3` fails; **`u=1` (left=1, right=0) preserves
  `A` and drives every state into `A` within 1 step**.  Thus the exhaustive
  policy search finds a constant open-loop policy too: sensing is a verified
  channel property here but is **not necessary** for regulation of this tiny
  block.
- **Regulation policy search (exhaustive over declared policy space):**
  `k_enter = 1`, policy space sizes `4^4 = 256` (word), `4^2 = 16` (1-bit
  readouts).  Valid policies: `word 32/256`, `parity 2/16`, `left_bit 2/16`,
  `right_bit 2/16`; lexicographically first word policy
  `pi(00)=01, pi(01)=00, pi(10)=01, pi(11)=00` maps `A={01,10}` into itself
  (`01<->10`) and every state enters `A` in `<=1` step (`4/4` states; `2/2`
  invariance checks).  All searched spaces are enumerated exhaustively.

### 4.4 Self-modification

Declared 5-state program-indexed machine with one external input bit `a` and
**no external program port**: program 0 states `('p0',c)` (`c in {0,1,2}`)
increment and ignore `a`; at `c=2` the next transition switches to program 1
`('p1',0)`; program 1 states `('p1',s)` latch `a` and stay in program 1.

- All-ones trajectory: `('p0',0) -> ('p0',1) -> ('p0',2) -> ('p1',0) ->
  ('p1',1) -> ('p1',1) -> ('p1',1)`; program sequence `[0,0,0,1,1,1,1]`,
  unique switch step `3`.
- **Self-determined timing:** over all `32` input words of length 5 the
  program-index sequence is identical (`32/32`), so the switch is internally
  triggered by the state, not by the input.
- **Transition laws differ:** `5` of `6` compared entries differ between the
  program-0 and program-1 transition laws.
- **Negative control:** a fixed-program machine yields `0` program switches
  over all `32` input words.
- Chemistry-side analogue: `412/1258` resolved experiments contain a declared
  coarse template-class transition (input/output species sharing
  `(kind, charge, q, e)` with distinct IDs); this is a coarse observable
  count, not an object-identity claim.

### 4.5 Self-reproduction: construction and obstructions

**Construction — Rule-90 single-cell duplication (independently reproduced).**
Own all-256 scan on the zero-padded width-9 line with single `1` at cell 4:
exactly `16` rules map it to two separated `1`s at cells `3` and `5`
(`{18,26,50,58,82,90,114,122,146,154,178,186,210,218,242,250}`), matching the
derived bit conditions `f(000)=0, f(001)=1, f(100)=1, f(010)=0`.  Rule 90
rows: `000010000 -> 000101000 -> 001000100 -> 010101010` (one-counts
`1,2,2,4`).  Lucas-theorem closed form (cell `p + 2k - t` is 1 iff `k` is a
bit-submask of `t`) matches direct CA on `T=0..32` (`33` time steps, `0`
mismatches) — a second exact certificate for the additive construction.

**Obstruction 1 — Rule-184 particle-number conservation.** Local identity
`f_184(l,c,h) - c = l - l*c + c*h - c` holds on all 8 triples (`0`
failures).  Summing on a ring telescopes (`ring_states_checked = 510` for
`n=1..8`, `0` failures), so particle number is exactly conserved; all `36`
single-particle ring states stay single-particle (`0` failures).  On a
zero-padded open line the count identity is
`P(F(x)) = P(x) - x_{N-1}` (`126` states `n=1..6`, `0` failures).  Hence on a
ring a single particle can never evolve into two separated particles: `1 -> 2`
self-reproduction is impossible for the Rule-184 particle object.

**Obstruction 2 — modular charge balance.** For a single-product-type reaction
converting `m` copies of a species of charge `q` into `n > m` copies of the
same species, charge balance mod `p` requires `(n - m) q == 0 mod p`.  Exact
arithmetic over `p in {2,4,7,14}` (`m in {1,2}`, `n in m+1..3`):
for `p=14`, `m=1`, `n=2` the **only** allowed charge is `q=0`; no nonzero
charge can self-duplicate 1->2 in a closed charge-balanced single-product
reaction.  For `p=14`, `m=1`, `n=3` charges `q in {0,7}` are allowed (order-2
charge requires 3 copies, not 2).  The committed Stage-A self-constructing
witnesses (`4` entries, two unique patterns) are charge-balanced
(`4/4` checks mod 14, `0` failures) precisely because they emit compensating
interface species (e.g. `R110-round1-exp0256`: incoming charge sum `10 mod 14`,
outgoing `10 mod 14`, duplicated charge-2 interface compensated by a charge-6
interface).

**Obstruction 3 — additive mass and multiplicity (exact small multiset
chemistry).** With species `{X,R}` and masses `m(X)=m(R)=1`, over all `14`
multisets of size `<=4`: a mass-balanced rule from a single `X` (mass 1) can
only emit `{X}` or `{R}` (`196` pair checks, `0` failures), never two copies of
`X`; multiplicity-nonincreasing rules (`|out| <= |in|`) likewise cannot create
two copies (`0`).  Sharpness: the resource rule `(X,R) -> (X,X)` is
mass-balanced (`2 = 2`) and reaches `{X,X}` from `{X,R}` in one step (bounded
BFS depth 4).  The obstruction requires both a positive additive invariant and
mass-balanced rules; non-conserved CA systems such as Rule 90 escape it.

## 5. Counterexample / negative-control ledger

| naive claim | verdict | exact witness |
|---|---|---|
| a finite grammar can only generate finitely many species | refuted | unary concatenation schema: grammar size 2, `2^r` species at round `r` |
| a fixed point of a width-truncated operator is globally closed | refuted | width-2 truncation `{1,2}` fixed while untruncated next round adds `{3,4}` |
| monotone non-extensive iteration always stabilizes (context) | not used here | closure operator includes cumulative union; exhaustive `n=2` check passes |
| persistent localized modes are autonomously restored under single-bit perturbations | refuted (bounded scan) | Rule-110 glider `0/8` restored; Rule-184 car `0/7` restored to 1-particle mode |
| sensing is necessary for regulation on the 2-cell Rule-184 block | refuted | constant open-loop input `u=1` preserves `A` and drives all states into `A` in 1 step |
| a single nonzero-charge species can self-duplicate 1->2 in a closed charge-balanced single-product reaction (p=14) | refuted | modular obstruction: only `q=0` allowed |
| a mass-balanced single-copy chemistry self-reproduces from `{X}` | refuted | exact multiset check: only `{X}`/`{R}` reachable |
| Rule-30 single seed is a localized bound mode within caps | refuted (bounded) | spans `2t+1` up to `61`, no rigid `(q,d)` with `q<=6, |d|<=6` |
| a Rule-184 alternating domain-wall pair persists forever on ring 80 | refuted | exact finite-state cycle: transient 35, cycle 2 (walls wrap and annihilate) |
| chemistry-side template transitions identify object self-modification | not claimed | coarse observable `(kind,charge,q,e)` count `412/1258`; declared non-identity |

## 6. Honest assessment of Level-III reach

**Achieved with exact finite certificates:**
- sensor/actuator/memory channel classification (canonical controls and
  Rule-184 block transducer);
- exhaustive deterministic regulation policy for the declared 2-cell
  Rule-184 block and declared readouts, with invariance and bounded entry
  certificates (`32` word policies, `2` policies for each 1-bit readout);
- all-time induction persistence certificates for the Rule-184 car and
  Rule-110 glider on declared pure-shift backgrounds;
- an explicit finite self-modification machine with internally triggered,
  input-independent program switch;
- an explicit self-reproduction construction (Rule 90 single-cell duplication
  with Lucas certificate) and three exact obstructions (Rule-184 particle
  number, modular charge, mass/multiplicity).

**Not achieved / refuted (no overclaim):**
- no autonomous restoration/error correction of the persistent lattice modes
  under single-bit perturbations without actuation (`0/8` glider, `0/7` car);
- on the tiny 2-cell block, a constant open-loop actuator input already
  suffices, so this is not a demonstration that sensing is required for
  regulation;
- no general self-reproducing composite/glider construction was found within
  the declared panel/caps; the Stage-A interface multiplication witnesses are
  finite-round, 3-token, charge-compensated morphism-count multiplications;
- the 21-species self-sustaining core is a finite data-derived organization
  inside committed caps, not a global chemistry closure;
- no biological reproduction, agency, universal computation, or physical
  constant claim is made.

**Open question (conjectural).**  Whether the declared ECA panel contains a
localized object that is both self-reproducing and error-correcting (a
self-maintaining composite with a nontrivial perturbation-restoration basin)
is left open; the bounded scans here exclude only the declared small seeds,
cells and horizons.

## 7. Limitations, caps, and next step

- All caps are recorded in `data/results.json["caps"]` and
  `manifest.json["parameters"]`: glider window `600`, horizon `90`; car window
  `160`, horizon `60`; Rule-30 window `160`, horizon `30`;
  Rule-184 alternating ring `80`, horizon `45`; policy cap `100000`; Lucas
  horizon `32`, window `90`; conservation `max_n=8`; multiset max size `4`.
- Stage-A data-derived counts are exact for the committed files/hashes above
  and Stage-A caps; unresolved entries are preserved, never assigned outcomes.
- The induction certificate proves persistence for the declared infinite
  pure-shift background and declared compact defect support only; it does not
  claim arbitrary configurations or rings.
- The regulation policy is not a general CA controller synthesis theorem; it
  is an exact exhaustive result on the declared block/readouts.
- The self-modification machine is an abstract finite construction; the
  chemistry-side analogue uses a declared coarse observable equivalence.
- **Next step:** hand the induction-certificate schema, the exact regulation
  policy search and the three obstruction checks to the adversarial lanes; a
  concrete next construction target is a larger block transducer with a
  declared perturbation channel where constant open-loop fails and a sensor
  policy is strictly necessary, and a search for a composite object whose
  perturbation basin is nontrivial.
