# Round-14 lane A2 (`org-discovery`): bounded automatic discovery of self-maintaining organizations

Owner: `round14-org-discovery`. Owned paths:
`experiments/round14_org_discovery/` and `tests/test_round14_org_discovery.py`.

Reproduce:

```bash
python3 -m experiments.round14_org_discovery.run_all   # ~60 s, writes data/results.json + manifest.json
python3 -m pytest -q tests/test_round14_org_discovery.py
```

Everything below is exact integer / boolean / rational (`fractions.Fraction`)
arithmetic plus SHA-256 over canonical JSON / bit-row strings on finite lines
and finite rings. No floating point is used. Every result is bounded by the
explicit finite caps in `data/results.json["caps"]` and `manifest.json`
`parameters.caps`; bounded scans never establish asymptotic or unbounded
claims, and no biological-agency, actual-life, physical-constant or
completed-theory claim is made.

## 1. Conventions and declared objects

- **ECA rule:** `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`.
- **Ring/line:** cell `i` is bit `i`, cell 0 leftmost; ring neighbours
  `i-1, i+1 mod N`; finite lines use exact infinite-vacuum boundary padding:
  with far phases `(A,B)` the left neighbour of cell 0 at time `t` is
  `phase_{A+s*t}[-1]` and the right neighbour of cell `n-1` is
  `phase_{B+s*t}[n]`.
- **Pure-shift background/ether:** primitive word `w` of minimal spatial period
  `p` with `F_R(w) = shift_s(w)`, `shift_s(w)[i] = w[(i-s) mod p]`,
  `L = p / gcd(p,s)`, phase `phi in Z_p` with `phase_phi[i] = w[(i-phi) mod p]`.
  Both raw `s in 0..p-1` and signed representative are reported.
- **Rigid morphism / species:** a molecule is a localised `0 -> 0` vacuum-phase
  defect and an interface is a localised `0 -> delta` domain-wall morphism,
  `delta = (B-A) mod p`. A species is *rigid* if there exist `q >= 1`,
  `|e| <= q` with `e = s*q (mod p)` and `rows[t+q][i] = rows[t][i-e]` on the
  declared interior for all checked `t`. Canonical signature:
  `(kind, charge, q, e, canonical shape q-cycle)`, canonicalised by
  lexicographically minimal cyclic rotation of the shape cycle. Spatial
  translation, temporal phase rotation and background phase shift are gauges;
  reflection is **not** used.
- **Canonical ID:** `R{rule}-M-{sha256(signature)[:12]}` or
  `R{rule}-I-{...}`. No Rule-11 letter/name is hardcoded.
- **Reaction network:** nodes are the finite vocabulary `V` of minimal-grain
  species; an exact pair-collision experiment places two species in the
  approaching order at a declared gap on a finite line, simulates the rule for
  `reaction_horizon`, and classifies the final row by an exact minimum-token
  template parser with multi-time kinematic consistency. Outcome classes:
  `pass_through`, `annihilation`, `emergent_known`, `ambiguous`, `unresolved`,
  `unresolved_cap`, `foreign`. Only resolved reactive outcomes (all products
  in `V`, outgoing multiset != incoming multiset, no ambiguity/foreign/cap)
  are directed hyperedges.
- **Algebraic organization:** a nonempty `O subset V` with `Prod(O) = O`,
  where `Prod(X)` is the union of products of all resolved reactive reactions
  whose reactant multiset is contained in `X`. `Prod(O) subset O` is closure
  and `O subset Prod(O)` is self-sustenance (every member is produced by an
  internal reaction). Pass-through outcomes are excluded so that trivial
  `a+b -> a+b` pairs do not make every subset self-sustaining.
- **Dynamical closure / organizational closure:** kept distinct from algebraic
  closure. A ring trajectory is *dynamically closed on a subset* when every
  checkpoint row parses uniquely into vocabulary species all inside a declared
  organization `O`. It is a *full organization realization* only when the
  trajectory also covers every species of `O` and shows recurrent internal
  interactions. "Candidate organizationally self-maintaining" is reserved for
  that full case; perturbation/repair and reproduction are out of scope for
  this Stage-A lane.

## 2. Declared caps (summary; exact values in `data/results.json`)

Background census `p_max=14` (primary Rule 110) or `p_max=8` (controls and
negatives). Seed discovery: line `n=320, center=160, margin=40, horizon=80`,
`t0_max=15`, `min_checks=15`, `q_max=10`, molecule seed length `<=6`, interface
seed length `<=2`. Alignments: `align_horizon=32`, `min_checks=12`.
Pair experiments: line `n=640, center=320, margin=60, gap=6, horizon=220`,
minimum-token parser `max_tokens=6`, `max_parses=8`, `max_nodes=30000`,
multi-time kinematic window `1`; alignment policy `canonical_first` (first
sorted valid alignment per species); pair caps `200` (elementary/control) and
`700` (read-species Rule 110). Organization enumeration cap
`max_closed_sets=30000`. Ring realization search: `N=560`, horizon `420`,
`start_gap=8`, `max_configs=14`, parser `max_nodes=8000`,
`vacuum_cut_pad=12`. Ring-1120 witness verification: `N=1120`, horizon `420`.

## 3. Algorithms and exact lemmas

### Lemma 1 (phase evolution and rigid residue)
On a pure-shift background of minimal period `p`, `F_R(phase_r) = phase_{r+s}`.
If `X_t = B_t xor D_t` and `D_{t+q} = shift_e(D_t)` with `X_{t+q} = shift_e(X_t)`
then `shift_{s q}(B_t) = shift_e(B_t)`, hence `e = s*q (mod p)`. The detector
therefore checks only the causal candidate shifts `|e| <= q` satisfying this
residue, and verifies rigidity by exact interior whole-row equality.

### Lemma 2 (signature gauge invariance)
Translation adds a common shift to both far phases and moves the anchor, leaving
the relative charge `delta = B-A mod p`, the normalised shape cycle and
`(q,e)` invariant. Temporal-origin shifts cyclically rotate the `q`-phase
shape list, removed by canonical cyclic rotation. Background phase shifts add a
constant to all phases. Reflection is not applied (Rule 110 reflects to Rule
124, so it is not a symmetry/dedup tool).

### Exact minimal-token template parser and kinematic consensus
The parser reconstructs a final row as a piecewise vacuum row plus XOR defect
templates of vocabulary species. It scans from the left with current domain
phase `phi`, finds the first mismatch from the phase-`phi` background, and
branches over templates matching exactly at that cell (molecule keeps `phi`;
interface changes to `phi + charge`). Iterative deepening returns parses with
the minimum number of morphism tokens. This removes spurious high-token
decompositions (e.g. replacing one interface by an ambiguous interface chain).
Because a single row cannot distinguish species sharing a shape but having
different `(q,e)` (e.g. sharp interfaces of equal charge and opposite velocity),
the classifier requires consistency of exact token identity, temporal phase
index and position across rows `T..T+window` under each species' exact
per-phase position step (computed from an isolated simulation and verified to
sum to `e` over one period `q`). Outcome classes unresolved/ambiguous/foreign
are counted explicitly and excluded from reaction edges.

### Decomposability filter
A molecule is removed as decomposable iff its phase shape cycle is exactly
tiled by at least two fixed-offset translated copies of strictly
smaller-width molecules with the same `(q,e)`. An interface is removed iff its
shape cycle is tiled by a sharp interface of the same `(q,e,charge)` plus at
least one molecule atom. This is a declared minimal-grain vocabulary policy and
is reported with explicit removal records. It leaves Rule 110's 19 elementary
species unchanged, reduces Rule 54 from 12 raw species to 4 atoms, and reduces
Rule 184 (alternating `01`) from 20 raw species to 4 atoms.

### Organization fixed-point algorithm
`Prod` is monotone. Descending iteration from the full vocabulary converges to
the greatest fixed point `G`. Restricted to `G`, all closed sets
(`Prod(X) subset X`) are enumerated by Ganter's NextClosure and filtered by
`Prod(X) = X`; minimal cores are inclusion-minimal organizations. The
enumeration cap `max_closed_sets` is reported (`closed_enumeration_capped`).
For each organization we additionally report the exact count of internal
experiments by outcome class and check that no resolved reactive outcome with
reactants inside `O` escapes `O` (`closure_escape_count`).

## 4. Key exact results (bounded)

### Backgrounds
- Rule 110 (primary, max-p policy, `p<=14`): 5 pure-shift classes; selected
  `00010011011111`, `p=14`, `s=10` (signed `-4`), `L=7`.
- Rule 54 (max-p policy, `p<=8`): 4 classes; selected `00010111`, `p=8`,
  `s=5` (signed `-3`), `L=8`.
- Rule 184 control: pure-shift census has 33 classes for `p<=8`; we declare the
  natural alternating control background `01` (`p=2`, `s=1`, `L=2`) verified
  in the census. Max-p selection would instead pick `00000001` (`p=8`).
- Negative controls: Rule 0 `0` (`p=1`), Rule 255 `1` (`p=1`), Rule 30
  `00111` (`p=5,s=3,L=5`), Rule 90 `0010111` (`p=7,s=2,L=7`).

### Bounded discovery
- Rule 110: 2590 line seed simulations, 11728 rigid checks, exactly 6
  molecules + 13 interfaces = 19 species. These 19 canonical IDs and their
  complete alignment sets match the committed Round-13 elementary species
  exactly (19/19 IDs, 19/19 alignment sets; `independently reproduced`).
- Rule 54: 1240 simulations, 32269 rigid checks -> 9 molecules + 3 interfaces
  raw; filter keeps 1 molecule + 3 interfaces (8 decomposable molecules
  removed).
- Rule 184 (`01`): 250 simulations, 12442 rigid checks -> 16 molecules + 4
  interfaces raw; filter keeps 2 molecules + 2 sharp interfaces (14 decomposable
  molecules and 2 decomposable interfaces removed).
- Negative controls (Rules 0, 255, 90, 30): 120, 120, 1050, 700 seed
  simulations respectively; 0 rigid checks, 0 species -> vacuous.

### Rule 110 reaction networks and algebraic organizations
1. **Own elementary minimal-grain network (fully recomputed from rule):**
   19 species, 114 approaching pairs (`canonical_first`), outcome counts
   `emergent_known=68, annihilation=2, pass_through=3, ambiguous=1, unresolved=30,
   unresolved_cap=10`; 70 resolved reactive reactions. Descending fixed-point
   sizes `[19,11,10,9,7]`; 32 closed sets; 1 organization (size 7, all
   interfaces) with 11 internal resolved reactive experiments, 6 internal
   unresolved pairs and 0 closure escapes.
2. **Own read-species network (committed Round-13 species vocabulary read as
   data, collisions recomputed by our code):** 44 species, 667 approaching
   pairs (`canonical_first`), outcome counts `emergent_known=483,
   annihilation=8, pass_through=4, ambiguous=13, unresolved=73,
   unresolved_cap=86`; 491 resolved reactive reactions. Descending fixed-point
   sizes `[44,36,29,22,20,19]`; 358 closed sets; 1 organization (size 19) with
   108 internal resolved reactive experiments, 25 internal unresolved pairs and
   0 closure escapes.
3. **Committed Round-13 full Rule-110 reaction table (read as data; SHA-256
   recorded):** 1757 experiments (3 rounds: 266/591/900), outcomes
   `annihilation=13, composite_bound=4, domain_interface=832,
   emergent_known=408, emergent_new=1, unresolved=499`; 1258 resolved reactive
   reactions (256 distinct reactant/product masks). Descending fixed-point sizes
   `[44,38,32,24,23,22,21]`; 1879 closed sets (cap 30000 not hit); **4
   organizations** of sizes 9, 17, 18, 21; **2 minimal cores** of sizes 9 and
   17.
   - The 9-species core `{07db, 0d86, 17fe, 995b, 9e86, a398, ac19, ad07,
     M-1cc}` has **0 unresolved internal pair experiments** (46 internal
     experiments: `domain_interface=38, annihilation=6, emergent_known=1,
     emergent_new=1`) and 0 closure escapes. It is the only core in this
     committed table robust to every declared pair experiment with reactants
     inside it.
   - The 17-species core has 54 unresolved internal pair experiments, so it is
     an organization only under resolved-only closure; this is preserved as an
     explicit obstruction/caveat.
   - Independent verification sample of the committed table (stratified, up to
     6 per outcome class, 28 experiments with a unique reconstruction order):
     22 exact matches, 0 conflicts, 3 both-unresolved, 3 resolved where the
     committed entry was unresolved (our parser is strictly stronger on those
     rows), 3 skipped for non-unique species order. This is finite sampled
     reproduction, not a replay of all 1757 rows.
   - Note the 1258 resolved reactive rows include all resolved outcome classes;
     the 499 unresolved rows are excluded from reaction edges and counted
     separately.

### Dynamical realizability (bounded rings)
- **Ring-1120 domain-pair witness (read declaration, independently verified):**
  reconstructing the initial row from the declared cuts/phases (`[0,8,0]`,
  cuts `[0,281,302,1120]`) reproduces the committed initial SHA-256
  `08ac3fb98e9fdc97...`, final SHA-256 `9b9f7c72e85053b6...` at `t=420`, and
  all six committed defect counts `11,67,123,179,235,291` exactly. The exact
  ring parser returns the unique multiset `{a398, ad07}` at every checkpoint.
  Both species lie in every committed organization (`algebraic_only` subset
  observation); the trajectory has persistent membership but no recurrent
  interactions and covers only 2/9 of the smallest core, so it is not a full
  organizational realization.
- **Bounded ring realization search (`N=560, horizon=420, 14 configs per
  organization`):**
  - committed 9-species core: 14 configs tested, 4 recurrent, 6 subset-membership
    configurations, maximum observed core coverage 3/9, no full coverage;
  - committed 17-species core: 14 configs, 5 recurrent, 10 subset, maximum
    coverage 2/17, no full coverage;
  - own 19-species read-species organization: 14 configs, 6 recurrent, 10
    subset, maximum coverage 2/19, no full coverage.
  Some configurations realize internal reactions (e.g. `0d86 + a398` producing
  the molecule `M-1cc`) and exact row recurrences (period often equal to the
  background temporal period 7), but **no trajectory covering the full species
  set of any organization was found within these finite caps**. Explicit
  obstruction: no full organization realization within the declared ring
  search caps; do not read absence as a theorem about larger rings/horizons.

### Classification
- Rule 110 primary: non-vacuous vocabulary; algebraic organizations exist
  (own elementary organization size 7; own read-species organization size 19;
  committed-network organizations sizes 9,17,18,21 with minimal cores 9 and
  17); partial ring trajectories stay inside organizations but no full
  organization realization -> `primary_class = algebraic_only` (with
  `partial_core_membership_realization_found = true`, full = false).
- Rule 54 control: non-vacuous vocabulary (4 minimal-grain species; 4 pairs:
  1 pass-through, 3 unresolved; 0 reactions; 0 organizations) ->
  `non_vacuous_no_algebraic_organization_within_caps`.
- Rule 184 control (`01`): non-vacuous vocabulary (4 species; 4 pairs:
  2 annihilation, 2 emergent_known; 4 reactions; 0 organizations) ->
  `non_vacuous_no_algebraic_organization_within_caps` (positive non-vacuous
  control satisfied).
- Negative controls Rules 0, 255, 90, 30: 0 species -> `vacuous`.

## 5. What is recomputed vs read (provenance)

Recorded with SHA-256 in `data/results.json["provenance"]`:
- Recomputed from rule: pure-shift background census/selection; bounded seed
  discovery; decomposability filter; alignments; per-phase kinematics; own pair
  experiments and exact template/kinematic parsing; algebraic fixed-point
  enumeration; ring-1120 direct simulation/hash/defect/parse verification;
  bounded ring realization search.
- Read as data (hashed, not trusted blindly): Round-13 Rule-110 complete 44
  species vocabulary (the 19 elementary subset is independently reproduced) and
  full 1757-experiment reaction table; Round-13 ring-1120 witness declaration;
  Round-11 Rule-184 alternating species summary; Round-12 panel closure summary.
- Independently recomputed checks: 19/19 elementary species IDs and alignment
  sets, stratified reaction sample (22 exact matches, 0 conflicts), ring-1120
  hashes and defect counts.

## 6. Limitations / explicit obstructions

- All organization results are for finite vocabularies and aligned pair caps;
  the own networks omit `unresolved`/`ambiguous`/`unresolved_cap`/`foreign`
  outcomes from reaction edges. The 19-species read-species organization and
  the 9-species committed core are robust to different degrees (25 vs 0
  internal unresolved pairs); only the 9-species committed core has zero
  internal unresolved pair experiments in its table.
- The read-species organization size 19 is not the same object as the committed
  9/17/18/21 organizations: species vocabulary (minimal-grain vs full), pair
  policy (`canonical_first`, 667 pairs vs all 1757 experiments), and alignment
  coverage change the algebraic fixed points. This is an expected gauge/cap
  dependence, not an inconsistency.
- The bounded ring search is a finite family of interface cycles (with at most
  one appended molecule), not a proof of dynamical impossibility. Observed
  recurrent configurations have exact row recurrence (frequently period 7 =
  background temporal period) and are dynamically closed on proper subsets;
  no full core realization was found within the declared caps.
- Rule 54 and Rule 184 conclusions depend on the declared background policy and
  minimal-grain filter; the Rule-184 `01` control differs from the max-p
  `00000001` background selected by the primary policy (declared explicitly).
- No semantic-closure theorem, long-horizon maintenance theorem, perturbation/
  repair, reproduction/heredity, or biological-agency claim is made. Bounded
  scans do not prove asymptotic claims.

## 7. Next step

Stage B can use the certified robust 9-species core and its 0-unresolved
internal pair certificate as the concrete organization candidate for
perturbation/recovery and resource-recruitment experiments, and can target the
existing partial periodic sub-configurations as seeds for a larger ring search
(non-equal spacing, longer horizon, molecule-enriched cycles) while keeping the
no-full-realization obstruction explicit unless a full-coverage trajectory is
constructed.
