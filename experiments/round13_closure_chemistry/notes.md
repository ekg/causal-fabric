# Round-13 lane A3 (`closure-chemistry`): iterated vacuum-phase vocabulary closure

Owner: `round13-closure-chemistry`.  Owned paths:
`experiments/round13_closure_chemistry/` and `tests/test_round13_closure_chemistry.py`.

Reproduce:

```bash
python3 -m experiments.round13_closure_chemistry.run_all   # ~45 s, writes data/results.json + manifest.json
python3 -m pytest -q tests/test_round13_closure_chemistry.py
```

Everything below is exact integer / boolean / rational (`fractions.Fraction`)
arithmetic plus SHA-256 over canonical serialisations on finite rings/lines.
No floating point is used.  All claims are bounded by the declared caps in
`data/results.json["caps"]` and `manifest.json["parameters"]`; finite-round
observations are not asymptotic theorems.

## 1. Conventions

- **ECA rule:** `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`.
- **Ring:** cell `i` is bit `i` of an integer, cell `0` leftmost; neighbours
  `i-1, i+1 mod N`; `shift_s(w)[i] = w[(i-s) mod p]` (pattern moves right for
  `s > 0`).
- **Finite line:** `n` cells with exact infinite-vacuum boundary padding.  For
  far phases `(A,B)` at time 0, the left neighbour of cell 0 at time `t` is
  `phase_{A+s t}[-1]` and the right neighbour of cell `n-1` is
  `phase_{B+s t}[n]`.  This equals the infinite-line evolution on every interior
  cell whose causal past does not leave the padded domain; the product margin
  (`product_margin = 60`) is checked explicitly by a boundary-strip test.
- **Pure-shift vacuum / phase:** a primitive word `w` of minimal spatial period
  `p` with `F_R(w) = shift_s(w)`, temporal period
  `L = p / gcd(p,s)` (or `1` for `s=0`).  Phase `r in Z_p` is the periodic word
  `phase_r[i] = w[(i-r) mod p]`; `F_R(phase_r) = phase_{(r+s) mod p}`.
- **Background selection (rule-only):** enumerate all pure-shift classes with
  minimal period `p <= p_max`; choose maximal `p`, then maximal `L`, then
  lexicographically smallest word.  For Rule 110 (`p_max=14`) this uniquely
  recovers `w = 00010011011111`, `p = 14`, `s = 10` (`signed_s = -4`), `L = 7`.
  Panel rules use `p_max = 8`.  Pure-shift only; Rule 54's Round-11 general
  temporal-cycle ether is not in this class (see background-sensitivity check).
- **Morphism / species:** a localised `A -> B` vacuum-phase morphism has
  asymptotic phase `A` on the left and `B` on the right.  We gauge-fix
  `A = 0` by spatial translation; the invariant relative charge is
  `Q = (B-A) mod p`.  `Q=0` with non-empty defect support is a **molecule**
  (`0 -> 0`); `Q != 0` is a **domain interface** (`0 -> delta`, `delta != 0`).
  A morphism is **rigid** on a finite line when there exist `q >= 1`,
  `|e| <= q` with `e = s*q (mod p)` and `rows[t+q][i] = rows[t][i-e]` on the
  declared interior for all checked `t` (`detect_rigid_line`).
- **Canonical signature:** `(kind, charge, q, e, canonical_shape_cycle)`, where
  - molecule phase shape = defect support relative to the evolving phase-0
    vacuum, normalised to its smallest occupied offset;
  - interface phase shape = interface defect support relative to the cut
    `l = first cell differing from the left phase`, using the right phase as
    reference on `[l, r]`; empty support at all phases is a sharp interface;
  - the `q`-phase list is canonicalised by lexicographically smallest cyclic
    rotation.
  Equivalence/gauge: spatial translation, temporal origin/phase rotation,
  background phase shift; relative charge `Q` is invariant.  Reflection is
  **not** used (reflected Rule 110 is Rule 124).
- **Canonical ID:** `R{rule}-M-{sha256(canonical signature)[:12]}` for
  molecules and `R{rule}-I-{...}` for interfaces.  No Rule-11 letter/name is
  hardcoded.
- **Closure operator:** synchronous rounds,
  `P_{n+1} = P_n union Products_2(P_n,P_n) union P_3(P_n)` where `P_3` is a
  declared bounded three-body/interface probe set.  Proposals are generated
  from the vocabulary at the start of the round; a new species is committed
  only after the whole product outcome is certified (no species leaks from
  unresolved outcomes).  Provenance records the first producing experiment.
- **Outcome classes (exclusive):** `annihilation`, `emergent_known`,
  `emergent_new`, `composite_bound` (new molecule with width > max input
  width), `domain_interface` (outgoing product contains interface morphisms /
  persistent vacuum-phase domains), `unresolved`, `foreign` (caps/window
  violated).  `unresolved` and `foreign` are excluded from conservation rows.
- **Cost/grammar separation:** total species/molecule count is reported
  separately from the generating grammar size `=|elementary species| + |distinct
  productive reaction rules over composite species|`.

## 2. Lemmas and exact algorithms

### Lemma 1 (phase evolution)
If `x[i] = phase_r[i] = w[(i-r) mod p]`, then because the radius-one rule is
translation invariant, `F_R(x)[i] = F_R(w)[(i-r) mod p] = w[(i-r-s) mod p] =
phase_{r+s}[i]`.  Verified exhaustively on the selected Rule-110 ether
(`p=14`, tests).

### Lemma 2 (rigid-morphism residue)
For `X_t = B_t xor D_t` with pure-shift `B_t = shift_{s t}(B_0)` of minimal
period `p`, if `D_{t+q} = shift_e(D_t)` and `X_{t+q} = shift_e(X_t)` then
`shift_{s q}(B_t) = shift_e(B_t)`, hence `e = s*q (mod p)`.  Conversely,
rigidity is checked directly by whole-row equality on the interior, with
candidate shifts restricted to the causal set `|e| <= q` and `e = s*q (mod p)`.
This is exact and excludes the bare vacuum (which has no causal rigid
representative with non-empty defect).

### Lemma 3 (canonical signature gauge invariance)
Translation changes absolute phases `(A,B)` by a common additive shift and
moves the anchor; the gauge-fixed relative charge `delta=B-A mod p`, the
translation-normalised shape cycle and the kinematics `(q,e)` are invariant.
Temporal origin shifts rotate the `q`-cycle, and the canonical cyclic rotation
identifies the same class.  Background phase shifts add a constant to all
phases and leave `delta` invariant.  No reflection is applied.

### Lemma 4 (composition charge identity)
For a chain of interfaces with relative phase sequence
`0 = r_0, r_1, ..., r_k` and charges `Q_j = r_j - r_{j-1} mod p`, the product
charge is telescoping: `sum_j Q_j = r_k mod p`.  Every resolved product in this
lane records exact incoming/outgoing charge sums and checks equality mod `p`
(178/412/668 checks in the three Rule-110 rounds, 0 failures).

### Background selection and elementary discovery
- Pure-shift census: exact enumeration of primitive `p`-periodic words with
  `F_R(w)=shift_s(w)` for `p <= p_max`.  Rule 110 (`p_max=14`) yields 5
  pure-shift classes; selection picks `00010011011111` (`p=14, s=10, L=7`).
- Molecule seed scan: all window lengths `1..6`, all phase residues mod `p`,
  all non-vacuous bit patterns on the finite line (`discovery_horizon=80`,
  `t0_max=15`); a seed is accepted when exact line evolution is rigid with
  `q <= 10`, `min_checks=15`.  Rule 110 yields 6 elementary molecule species
  (2,590 line seed simulations, 11,728 rigid checks).
- Interface seed scan: `delta in 1..p-1`, all cut residues, patterns of length
  `0..2` at the cut (length 0 = sharp).  Rule 110 yields 13 elementary
  interfaces, including sharp `Q=8, q=4, e=-2` and sharp `Q=6, q=3, e=2`.
- Alignments: for every candidate `(u,a)` (temporal phase, anchor/cut residue)
  the exact line evolution with the template at that alignment is re-simulated
  and required to reproduce the canonical signature.  Every species in the
  results has at least one valid alignment.

### Product experiment and exact outcome classification
1. Build a finite-line configuration by `build_token_layout`: tokens
   (molecules/interfaces) are placed left to right with exact residue relations
   `molecule anchor = a + phi mod p`, `interface cut = a + phi_left mod p`;
   the row is the piecewise vacuum row XOR the concatenated template masks.
2. Simulate with exact vacuum padding to `product_horizon` (220 for Rule 110).
   Boundary strips must match the declared far phases; otherwise `foreign`.
3. At final time `T`, run a variational phase segmentation DP over all phases
   (`O(M p)` with switch penalty) and then an exact fixed-sequence cut fit
   (`O(k M)` prefix-minimum DP).  One phase -> molecule branch; multiple phases
   -> domain-interface chain branch.
4. **Molecule branch:** defect `D_T` relative to the time-`T` phase-0 vacuum.
   Known molecule templates are matched only when `(u,(o-A_T) mod p)` is an
   exact valid alignment residue.  A leftmost recursive peel (capped nodes)
   extracts known matches and unknown localised segments (gap split 6, width
   cap 40).  Each unknown segment is re-injected into a fresh phase-0 line at
   the same translated alignment residue and certified by exact rigidity +
   canonical signature.  Failure gives `unresolved`.  All objects are certified
   before any new species is committed.
5. **Chain branch:** relative phase sequence `rels` is fitted over a final
   window by exact fixed-sequence cut DP; require cost <= `chain_cost_cap=16`,
   positive domain lengths at `T`, mismatch cells within `chain_assign_radius`
   of cuts, and re-injection of every interface boundary into a fresh
   `(0,delta)` line.  Each certified interface's `(q,e)` is cross-checked
   against observed cut displacement `cut(t+q)-cut(t)=e` over the window.
   All boundaries certify before new interface species are committed.
6. **Conservation nullspace:** for each round, build the stoichiometry matrix
   `M[row, species] = out_count - in_count` over resolved experiments
   (excluding unresolved/foreign).  Exact rational rank via `Fraction` and
   GF(2) rank give left-nullspace dimensions `n_species - rank`.

### Three-body / higher-order audit
Declared probes: sorted molecule triples where at least one adjacent pair
approaches, plus three-interface chains from the first few interface species
with at least one approaching adjacent pair.  For each round, the union of
outgoing species from resolved two-input experiments is collected; a
three-body outcome containing an outgoing species outside that union is
recorded as a bounded `three_body_novel` witness (not an associativity
theorem).

## 3. Exact results (Rule 110 primary)

- **Background:** `00010011011111`, `p=14`, `s=10` (signed `-4`), `L=7`,
  `p_max=14`, 5 pure-shift classes in the cap.
- **Elementary vocabulary (round 0):** 19 species = 6 molecules + 13
  interfaces.  The 6 molecules match Round-11 species signatures exactly:
  `R110-S03, S04, S05, S06, S07, S08` (exact `(q,e,canonical shape cycle)`).
  Interfaces are new in this vocabulary; the witness interfaces are
  `R110-I-a398b2c4e686` (`Q=8,q=4,e=-2,width=0`) and
  `R110-I-ad0723260fe9` (`Q=6,q=3,e=2,width=0`).
- **Iterated closure (3 rounds, exact counts):**

| round | proposals | run | truncated | outcome counts | new species | species after | nullity Q | nullity GF2 | charge checks / failures |
|---:|---:|---:|---|---|---:|---:|---:|---:|---|
| 1 | 266 | 266 | no | annih 2, composite_bound 2, domain_interface 112, emergent_known 62, unresolved 88 | 13 (2 molecules, 11 interfaces) | 32 | 1 | 2 | 178 / 0 |
| 2 | 591 | 591 | no | annih 5, composite_bound 2, domain_interface 242, emergent_known 162, emergent_new 1, unresolved 179 | 11 (3 molecules, 8 interfaces) | 43 | 0 | 1 | 412 / 0 |
| 3 | 1047 | 900 | **yes** | annih 6, domain_interface 478, emergent_known 184, unresolved 232 | 1 (interface) | 44 | 1 | 2 | 668 / 0 |

- **Final vocabulary:** 44 species = 11 molecules + 33 interfaces; 19
  elementary + 25 composite; interface charges 1..13; molecule velocities
  `0/1`, `2/3`; interface velocities `-1/2`, `-4/15`, `0/1`, `1/5`, `2/3`.
  Generating grammar size 150 = 19 elementary species + 131 distinct productive
  reaction rules, kept separate from the total species count 44.
- **Observed finite-round classification:** primary
  `combinatorial_chemistry_within_caps`, `closure_status = capped_open`.
  Flags: finite strong closure false; weak fixed point false; growing species
  in repeated rounds true; hierarchy widths strictly increasing false
  (round max new widths `[20, 27, 18]`); breakdown present true / dominant false
  (232/900 final unresolved); self-constructing witness found true;
  product cap truncated final round **true**; species cap reached false.
  These are observed finite-round facts; no asymptotic/unbounded claim follows.
- **Three-body audit:** 60 three-body experiments across rounds; 4 novel
  witnesses (round 1: 3, round 2: 1), e.g. a molecule triple producing
  `R110-M-99789fd17b08` (`q=7,e=0,width=18`) not present in any resolved
  two-input outcome of round 1.
- **Self-constructing witnesses (bounded):** two unique interface
  multiplication cases repeat in rounds 1 and 2, e.g.
  `R110-I-ac19a3d60b1b` appears once in the incoming multiset and twice in the
  outgoing multiset of a three-token interface/molecule chain; similarly
  `R110-I-9e8668668a26` goes from 1 to 2.  These are exact finite-round
  morphism-count multiplication witnesses, not biological reproduction or
  agency claims.

## 4. Domain/morphism-aware vs Round-11 reference-biased comparison

Round-11 data (`experiments/round11_collisions/data/results.json`, SHA-256
recorded in `comparison_round11`) was parsed as data only (no Round-11 code
imported).  Exact ID mapping (`mapping_table`):

- Our 6 elementary molecules map exactly to `R110-S03..S08` by equality of
  `(q,e,canonical cyclic shape cycle)`.
- Our round-1 composite molecule `R110-M-b03e3ef3236c` maps exactly to
  Round-11 emergent `R110-N03` (`q=7,e=0,width=20`, sizes
  `[8,5,10,11,10,13,11]`).
- Unmapped Round-11 IDs: `R110-S01`, `R110-S02` (wider-seed species outside
  our declared elementary seed caps) and `R110-N01`, `R110-N02` (not produced
  in our declared 3-round/alignment caps).  No Round-11 counterpart exists for
  any interface species (Round-11 vocabulary is reference-biased molecules).

**Cases where domain-interface products change the closure verdict:**

1. **Rule-110 `S05+S03` collision:** Round-11 reference-biased collision table
   records all 42 entries of `(R110-S05, R110-S03)` as `unresolved` growing
   residual.  Our domain/morphism-aware closure resolves the same collision
   (exact witness `R110-round1-exp0000`, inputs mapping to `S05` and `S03`) as
   `domain_interface`: relative phase sequence `[0,2,8,0]` = three known
   interfaces `R110-I-ac19a3d60b1b` (`Q=2,q=4,e=-2`) +
   `R110-I-ad0723260fe9` (`Q=6,q=3,e=2`) twice, cuts at `T` `[305,352,414]`,
   kinematics check 33/32/34 consecutive exact cut-delta checks.  Thus the
   closure verdict changes from `unresolved` to resolved known products.
2. **Shifted-6 ether interval witness (ring 1120):** the user-provided witness
   (interval `[281,302)` replaced by ether shifted by 6) is an exact
   composition of the two discovered sharp interfaces.  Exact certificate:
   defect counts at `t=0,84,168,252,336,420` are
   `[11,67,123,179,235,291]`; for every `t=0..420` the row is exactly piecewise
   `phase_0` outside `[l_t,r_t)` and `phase_{8+s t}` inside (0 failures);
   `l_{t+4}-l_t = -2` (left interface, charge 8, velocity `-1/2`) and
   `r_{t+3}-r_t = +2` (right interface, charge 6, velocity `2/3`) on every
   step; charges `8+6 = 0 mod 14`.  Under the reference-biased defect
   vocabulary this is an unbounded growing defect; under the domain-interface
   vocabulary it is two known rigid interfaces.

Experiment sets are not replayed one-to-one: our vocabulary, caps, line vs
ring, and alignment coverage differ; the comparison is of declared outcomes.

## 5. Panel classification within caps

Panel background policy: pure-shift, maximal `p <= 8`, maximal `L`, lexicographic
tie-break; required panel uses `molecule_seed_len_max=5`, 2 rounds, product
horizon 160; controls 170/204 use seed cap 2 and 1 round.

| rule | background (p,s) | elementary species | final species | observed primary class | rounds (experiments / new) |
|---:|---|---:|---:|---|---|
| 110 | `00010011011111` (14,10) | 19 | 44 | combinatorial_chemistry_within_caps | 3 rounds: 266/13, 591/11, 900/1 (cap) |
| 54 | `00010111` (8,5) | 10 | 11 | weak_fixed_point_with_unresolved | 2 rounds: 21/1, 28/0; 17 unresolved final |
| 184 | `00000001` (8,1) | 61 | 61 | ballistic_no_approaching_products_within_caps | no approaching pairs |
| 30 | `00111` (5,3) | 0 | 0 | vacuous | negative control |
| 45 | `00010111` (8,6) | 0 | 0 | vacuous | negative control |
| 22 | `0001011` (7,4) | 0 | 0 | vacuous | negative control |
| 90 | `0010111` (7,2) | 0 | 0 | vacuous | negative control |
| 0,255,8 | `0`/`1` fixed points | 0 | 0 | vacuous | negative controls |
| 170 (control) | `00000001` (8,7) | 16 | 16 | ballistic_no_approaching_products_within_caps | no approaching pairs |
| 204 (control) | `00000001` (8,0) | 16 | 16 | ballistic_no_approaching_products_within_caps | no approaching pairs |

**Aliasing / background sensitivity:** re-running elementary discovery on
alternative pure-shift backgrounds changes the vocabulary exactly:
Rule 184 `01` (p=2) gives 16 molecules + 4 interfaces vs selected `00000001`
(p=8) 36 + 25; Rule 54 `0011` (p=4) gives 0 + 0 vs selected `00010111` (p=8)
7 + 3; Rule 110 `0111` (p=4) gives 7 molecules + 1 interface vs selected
p=14 ether 6 + 13.  Thus the closure/chemistry verdict is background-gauge
dependent; the selection policy is declared, not intrinsic.  Translation/phase
gauge alignment checks on a sample species: 4 checks, 0 failures.  Rule 110
reflection conjugates to Rule 124 (not a symmetry); no reflection dedup used.

## 6. Limitations and open risks

- Pure-shift backgrounds only; Rule 54's Round-11 temporal-cycle ether is a
  general cycle and is not in this lane's background class.  Background choice
  changes vocabulary and closure verdict (Section 5).
- Elementary seed caps (`<=6`/`<=2`) miss wider-seed species (Round-11 `S01`,
  `S02`); closure products depend on declared alignment coverage, product
  horizon, caps and deterministic proposal order.  Round 3 is truncated at
  900/1047 proposals, so the reported open state is not a global fixed point.
- `unresolved` remains a large class (88/266, 179/591, 232/900); these are
  preserved, not forced into a particle or interface interpretation.  The
  variational segmentation/chain parser and re-injection certificates are
  bounded capsules; an unmodelled multi-velocity residual can be declared
  unresolved.
- New interface species with larger widths (up to 20) discovered as products
  are exact rigid morphisms by re-injection + alignment reproduction within
  caps, but their "elementary vs composite interface" separation follows
  provenance (seed vs product) rather than an intrinsic irreducibility proof.
- Conservation nullspace dimensions are computed on the resolved subset of
  each round and therefore depend on which entries are unresolved and on the
  truncated proposal set; they are not asymptotic conservation theorems.
- The self-constructing witnesses are finite-round morphism-count
  multiplication in declared chains; no claim of biology, agency, or universal
  self-reproduction is made.
- Finite-round classifications (`combinatorial_chemistry_within_caps`, widths,
  breakdown flags) are observations inside caps, never asymptotic proofs.

## 7. Next step

Hand off the canonical interface vocabulary, the resolved `S05+S03` chain
witness, the `N03` composite match, and the round-by-round tables/hashes to
`closure-theory`, `unified`, and adversarial lanes.  Priority checks for an
independent lane: (i) test all interface alignments (not only the canonical
alignment) for interface-pair products; (ii) re-examine whether the new
product-only interfaces admit decompositions into smaller known interfaces;
(iii) extend the three-body audit to direct-versus-sequential predictions at
matched alignments; (iv) compare pure-shift panel verdicts against
general-temporal-cycle backgrounds.
