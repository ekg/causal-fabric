# Round-13 lane A2 — reference-free multi-vacuum discovery and compressed admissible-configuration representation

Owner: `round13-refdom_discovery`.  All arithmetic is exact Python integer /
Boolean / rational (`fractions.Fraction`); there is no floating point, no RNG
state and no wall-clock dependence in discovery or certificates.  Every search
has explicit finite caps; no bounded scan is used to assert an unbounded or
asymptotic statement.

## 1. Conventions and declared objects

- **Rule:** `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`, `R in 0..255`.
- **Ring:** cell `i` is bit `i`; cell 0 is leftmost; neighbours `i-1,i+1 mod n`;
  open blocks zero-padded (this lane only uses rings).
- **Shift:** `shift_s(w)[i] = w[(i-s) mod p]` (pattern moves right for `s>0`);
  `rotate_int(x,s,p)` implements exactly this map on bit integers.
- **Background orbit:** a temporal cycle of `F_R` on primitive words of minimal
  spatial period `p` (rule-only functional-graph enumeration up to `p_max`,
  deduplicated into spatial-shift classes by the lexicographically least word
  over all rotations of all cycle states).  A shift orbit has
  `F_R(w) = shift_s(w)`, `L = p/gcd(p,s)`; fixed points have `L=1,s=0`; general
  temporal cycles (e.g. Rule 54 `0001`) have `shift_s=None` and an ordered
  cycle `W[0..L-1]`.
- **Spacetime vacuum phase:**
  - shift orbit (including fixed points): `pred(i,t) = base[(i - psi - s*t) mod p]`,
    `psi in Z_p`; multiplicity `p`.  The pairs `(tau,theta)` with
    `pred(i,t) = W[(t+tau) mod L][(i-theta) mod p]` are gauge-redundant under
    `(tau,theta) ~ (tau+u, theta - s*u)`, so this lane uses the reduced
    coordinate `psi` and reports the redundancy.
  - non-shift temporal cycle: `pred(i,t) = W[(t+tau) mod L][(i-theta) mod p]`,
    `(tau,theta) in Z_L x Z_p`; multiplicity `L*p`.
- **Gauge group (declared):** global spatial rotation of a phase (spatial origin
  shift), global time-origin shift (shifts `tau`), base-word rotation for shift
  orbits (absorbed in `psi`), plus boundary placement where two phase templates
  agree locally.  Reflection is **not** used as a symmetry (Round 11 refuted
  left-right reflection symmetry of Rule 110).
- **Phase vocabulary `V`:** a declared finite set of spacetime phases derived
  from the rule alone.  No phase is a privileged reference; all phases in `V`
  compete symmetrically in segmentation.
- **Domain segmentation:** at time `t`, phase `phi` matches cell `i` when
  `X_t[i] = pred(phi,i,t)`.  Candidate segments are intervals of maximal
  matching runs of length at least `L_req(phi)=max(min_domain_len, p_phi)`
  (at least one full period and the declared global minimum).  Candidate
  boundaries are restricted to endpoints of maximal matching runs of all phases
  (endpoint restriction lemma below).  The canonical tiling maximises covered
  cells, then minimises domain count, then lexicographically minimises the
  sorted tuple `(start,length,phase_id)`.  A full-ring phase match yields one
  full-ring domain (minimal count; `min(phase_id)` tie-break if several phases
  match the whole ring).  Uncovered cells form interfaces; a gap between
  consecutive domains is an interface (zero gap = sharp domain wall).
- **Interface/morphism:** ordered pair `A --p--> B` with interface gap template
  (uncovered word; empty for a sharp wall).  Charge
  `Q(p) = (psi_right - psi_left) mod p` is defined only when both phases belong
  to the same shift orbit (including fixed points); it is declared undefined for
  cross-orbit or non-shift temporal-cycle interfaces (reason recorded).
- **Composite excitation / bound state:** a bounded domain `B`
  (`length <= composite_max_domain_len`) with the same phase `A` cyclically on
  both sides, `A --p1--> B --p2--> A`, with both gaps sharp and tracked
  rigidly; this is a pair of morphisms closing around a bounded domain.
- **Reference-biased comparison baseline:** for ONE declared reference phase
  `phi_ref`, `D_t = {i : X_t[i] != pred(phi_ref,i,t)}` (Round-11 defect
  semantics).  This is only a comparison baseline; reference-free statements
  use the full phase vocabulary and domain/interface segmentation.
- **Compressed admissible-configuration graph (pangenome analogy formalized):**
  nodes = observed vacuum-phase templates; directed edges = observed interfaces
  (left phase, right phase, exact gap template; capped gaps are flagged and
  stored literally).  A configuration is a closed walk of alternating node and
  edge items (plus a start offset) through the graph.  Cost coordinates kept
  separate: `node_template_bits` (sum of phase periods `p`), `node_metadata_bits`
  (period, temporal period, kind tag, phase-coordinate bits),
  `edge_metadata_bits` (endpoints, gap length, gap template bits), and
  `walk_bits_total` (node index, domain length, edge index, start offset).  As
  in a variation/sequence graph, shared templates are nodes and admissible
  adjacencies are edges, and configurations are walks; here admissibility is
  the observed rule-derived phase/interface structure of the declared corpus,
  not an arbitrary input sequence set.  The graph represents only the declared
  corpus; it is not claimed to be a universal grammar.

## 2. Exact algorithms and certificates

### 2.1 Rule-only background orbit discovery

`enumerate_background_orbits` traverses the exact functional graph of `F_R` on
`p`-rings for `p=1..p_max`, keeps primitive cycles, canonicalises each cycle
under spatial rotation, reconstructs the temporal cycle from the canonical base
word, and records `(p,L,shift_s,kind)`.  Caps: `p_max=14`,
`orbit_class_cap=400`; truncation is recorded explicitly.  Each rule's orbit
set gets a SHA-256 hash.

### 2.2 Finite candidate phase vocabulary and corpus scoring

`build_phase_candidates` builds all spacetime phases of discovered shift orbits
(including fixed points) and all `L*p` phases of general temporal cycles with
`p*L <= phase_period_cap=128`; total candidates are capped (`candidate_cap=6000`).
For a declared corpus (3 deterministic LCG seeds per rule, ring `n=56`, horizon
240, times 217..240, 72 rows), `score_phase_candidates` computes for each phase
the exact total number of cells in maximal matching runs of length
`>= max(min_domain_len=4, p)`.  The declared vocabulary is the top
`vocab_cap=12` phases by `(score desc, hit_rows desc, max_run desc, p, phase_id)`;
truncation and sensitivity over caps `[4,8,12,16,24]` are reported.  No rule has
a hardcoded word in this path; all rows come from deterministic LCG seeds
evolved under the exact rule.

### 2.3 Endpoint restriction lemma (proof sketch)

Fix a row `X_t` and phases `V`.  Consider any non-overlapping tiling whose
domains match their assigned phases and have lengths `>= L_req`.  Slide a
domain boundary while both adjacent phases still match the cells it crosses;
this leaves covered cells and domain count unchanged.  Continue until the
boundary reaches a cell where one of the two phases stops matching, i.e. an
endpoint of a maximal matching run of one of the phases (or another domain
boundary already at such an endpoint).  Thus some optimal tiling (max coverage,
then min count) has every domain start/end in the finite endpoint set of all
maximal matching runs.  `segment_row` therefore enumerates all intervals between
endpoint pairs inside each maximal run (length `>= L_req`) and solves the cyclic
weighted-interval-scheduling problem exactly: at most one wrapping candidate can
be selected (all wrapping intervals contain cell 0), so the optimum is the
better of the non-wrapping instance and each wrapping candidate plus the best
schedule inside its complement.  Complexity is finite and deterministic; caps
bound the number of phases and row length.

### 2.4 Trivial exact certificates

For every segmented row, `verify_segmentation_exact` checks every domain cell
against its phase prediction, disjointness, coverage sum, and gap-length sum.
For graph records, `build_admissible_graph` reconstructs every row bit-exactly
from the walk (phase predictions + gap templates) and compares to the original
row.  Interface velocity certificates replay the exact per-step displacement
pattern over the observed finite horizon.  Force/charge sums around cycles are
checked exactly.

## 3. Exact finite results (declared caps)

### 3.1 Panel summary (`p_max=14, class_cap=400, vocab_cap=12, n=56, T=240, window=24`)

| rule | orbits | candidates | scored phases | vocab | rows single-phase full-ring | domain-count histogram | covered fraction | interface species (with velocity cert) | bound states | graph nodes/edges | graph combined bits / raw row bits | segmentation failures |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 110 | 20 | 614 | 362 | 12 | 48/72 | {1:48, 2:3, 3:9, 4:4, 5:8} | 997/1008 | 32 (1) | 0 | 10/32 | 2633 / 4032 | 0 |
| 54 | 35 | 843 | 386 | 12 | 0/72 | {2:5, 3:13, 4:19, 5:14, 6:6, 7:14, 8:1} | 433/504 | 98 (10) | 12 | 8/102 | 7898 / 4032 | 0 |
| 184 | 353 | 4222 | 488 | 12 | 0/72 | {3:48, 4:15, 5:9} | 3905/4032 | 46 (4) | 5 | 12/46 | 5307 / 4032 | 0 |
| 30 | 23 | 94 | 74 | 12 | 0/72 | 2..9 domains | 1261/2016 | 260 (8) | 12 | 5/260 | 14225 / 4032 | 0 |
| 45 | 41 | 331 | 282 | 12 | 0/72 | 7..12 domains | 3541/4032 | 253 (17) | 38 | 9/253 | 17599 / 4032 | 0 |
| 22 | 19 | 571 | 451 | 12 | 0/72 | 2..11 domains | 52/63 | 179 (10) | 26 | 9/179 | 12526 / 4032 | 0 |
| 90 | 86 | 1418 | 895 | 12 | 0/72 | 7..11 domains | 3361/4032 | 344 (9) | 13 | 12/344 | 17813 / 4032 | 0 |
| 0 | 1 | 1 | 1 | 1 | 72/72 | {1:72} | 1 | 0 | 0 | 1/0 | 437 / 4032 | 0 |
| 255 | 1 | 1 | 1 | 1 | 72/72 | {1:72} | 1 | 0 | 0 | 1/0 | 437 / 4032 | 0 |
| 8 | 1 | 1 | 1 | 1 | 72/72 | {1:72} | 1 | 0 | 0 | 1/0 | 437 / 4032 | 0 |

Total panel segmentation checks: 37645, failures 0; total graph reconstruction
failures: 0.  Compression is honest and not guaranteed: the graph is smaller
than raw rows for Rule 110 and for the trivial controls, larger for richer or
chaotic corpora within these small caps (graph static bits plus many distinct
gap templates are not amortised over only 72 short rows).

### 3.2 Primary bias witness: Rule-110 ring 1120, interval `[281,302)` shifted by 6

Rule-derived discovery (no hardcoded word in the search) uniquely recovers the
Rule-110 ether orbit `00010011011111` with `p=14, L=7, shift_s=10` (`s_signed=-4`).
The declared interval replacement "shifted by 6" corresponds, under
`shift_s(w)[i]=w[(i-s) mod p]`, to `s=-6 mod 14 = psi=8`; this reproduces the
exact witness defect counts.

- Every one of the 421 rows `t=0..420` segments into exactly **2 domains**
  (`psi=8` and `psi=0`) with **2 sharp interfaces** (`gap_len=0`).  Exact
  segmentation checks 472362, failures 0.
- Interface species and charges:
  - `psi=0 -> psi=8`, velocity `-1/2` (certificate `q=4,d=-2`, reduced
    `-1/2`), charge `Q=8`;
  - `psi=8 -> psi=0`, velocity `2/3` (certificate `q=3,d=2`), charge `Q=6`.
  - Sum of charges `8+6 = 14 = 0 mod 14` (exact check true).
- Interface trajectory reconstruction from the two linear boundary trajectories:
  2105 checks, 0 failures, reconstructed row hash equals source row hash.
- **Reference-biased detector** with single reference `psi=0`: defect counts at
  `t=0,84,168,252,336,420` are exactly `11,67,123,179,235,291` (declared
  expected post-hoc match true); full defect series hash recorded; maximum
  defect count 292.  Defect component count grows `5 -> 110` over the horizon
  while the reference-free segmentation has 2 interfaces at every time
  (component excess at `t=420`: 108).
- **Compressed representation cost** (exact bit coordinates):
  - raw spacetime `N*(T+1) = 1120*421 = 471520` bits;
  - admissible graph: 2 nodes, 2 edges; `node_template_bits=28`,
    `node_metadata_bits=26`, `edge_metadata_bits=30`, `graph_static_bits=84`;
    per-row closed-walk encoding total `15577` bits, combined with static graph
    `15661` bits (ratio raw/combined `471520/15661 ≈ 30.1`);
  - certified linear-trajectory encoding of the whole 421-row spacetime: 84
    static graph bits + 9 horizon bits + 67 + 55 trajectory bits = **215 bits**
    (ratio raw/trajectory `471520/215 = 94304/43 ≈ 2191`);
  - reference-biased bitmaps cost 471520 bits; position-list encoding of defect
    sets costs 707377 bits (grows with the alternate-phase domain).
- **Missing-phase identifiability limit:** removing the `psi=8` phase from the
  declared vocabulary turns the alternate-phase domain into an unresolved
  interface gap: at `t=0` one domain covers 1101 cells with a 19-cell gap; at
  `t=420` one domain covers 611 cells with a 509-cell gap.  Completeness of the
  declared vocabulary is therefore necessary for compact reference-free
  descriptions.
- **Boundary-placement ambiguity (gauge limit):** at every sampled time the
  `psi=0 -> psi=8` interface is unique (1 placement), while the
  `psi=8 -> psi=0` boundary can slide 3 cells to the right (4 admissible
  placements) because both phase templates match those cells; the canonical
  lexicographic tiling fixes one representative.  Globally, the two templates
  agree on 480 of 1120 cells at every time; the reported velocities are exact
  for the canonical placement.  This is a genuine gauge/identifiability limit of
  reference-free descriptions, not a physical ambiguity.

### 3.3 Rule-184 single particle as a bound pair of morphisms

Ring 56, single `1` in a `0` sea, horizon 20, declared `min_domain_len=1`:
every row segments into a 0-domain and a 1-domain (length 1).  The two directed
interfaces `0 -> 1` and `1 -> 0` each carry velocity certificate `1/1`; the
bounded `1`-domain is detected as one composite bound state (outer phase 0,
inner phase 1, inner length 1, velocity `1/1`).  Charge is undefined because the
two phases belong to different orbits (fixed `0` and fixed `1`).  This realizes
a particle as a composite `A --p1--> B --p2--> A` of two domain-wall morphisms.

### 3.4 Additional static multi-phase bias witnesses

- **Rule 184, all-zero fixed-point vacuum vs alternating `01` reference:**
  reference defect count 28 and defect component count 28 at every one of 17
  rows (each component length 1); reference-free representation is one
  full-ring `0` domain with zero interfaces (graph 1 node / 0 edges, combined
  cost 107 bits vs 2958 position-list bits).
- **Rule 90, `011` fixed-point phase repeated vs zero reference:** reference
  defect count 8 in 4 components (max run 2) at every row; reference-free
  representation is one full-ring `011` phase domain with zero interfaces
  (combined cost 78 bits vs 612 position-list bits).

### 3.5 Negative controls

- Rules 0, 255, 8: rule-only discovery finds a unique fixed-point orbit; all 72
  corpus rows are single full-ring domains with zero interfaces, zero species,
  one graph node and zero edges (reference-free equals reference-biased; no
  spurious multi-phase structure).
- Rules 30, 45, 22, 90 within caps: no row is covered by a single full-ring
  phase; domain counts are 2..12 and coverage changes monotonically with the
  declared vocabulary cap (e.g. Rule 30 sample row coverage 36 -> 51 cells as
  `vocab_cap` grows 4 -> 24; Rule 90 32 -> 54 cells).  This is reported as a
  vocabulary-cap sensitivity / overlapping-tiling obstruction, not as a claim
  about absence of backgrounds in these rules.

## 4. Limitations and overclaim control

- All panel results are **finite-scanned** on ring 56, horizon 240, sampled
  window 24, `p_max=14`, `orbit_class_cap=400`, `phase_period_cap=128`,
  `vocab_cap=12`; they do not prove anything about other sizes, longer
  horizons, or all initial conditions.
- The vocabulary scoring is a declared heuristic selection rule (top matched
  cells); changing `vocab_cap` changes coverage for chaotic rules (documented
  sensitivity).  No claim is made that top-score phases are "the" vacua.
- Phase labels carry declared gauges (spatial origin, time origin, shift-orbit
  `(tau,theta)` redundancy) and boundary placements can slide where templates
  agree; reference-free descriptions are identifiable only modulo these gauges
  plus the declared vocabulary.
- The compressed graph represents only the observed declared corpus; the
  pangenome analogy is formal (nodes = templates, edges = admissible interfaces,
  configurations = walks, costs separated) and does not claim a universal
  grammar or minimality.
- Only shift-orbit same-orbit interfaces have a defined phase-displacement
  charge; cross-orbit interfaces in this lane are recorded as undefined rather
  than assigning an arbitrary charge.
- No quantum/SR/physics, completed-theory, physical-constant, agency or
  biological-boundary claims.

## 5. Reproduction

From repo root:

```
python3 -m experiments.round13_refdom_discovery.run_all
python3 -m pytest -q tests/test_round13_refdom_discovery.py
```

`run_all` writes `experiments/round13_refdom_discovery/data/results.json` and
`experiments/round13_refdom_discovery/manifest.json`; source hashes in the
manifest are computed after final edits.  Expected runtime is ~14 seconds on the
development machine with deterministic output.

## 6. Next step

Merge this lane with A1/A5/A6 to reconcile phase/gauge/charge conventions and
extend the admissibility graph cost accounting to multi-corpus amortisation and
declared complete vocabularies; the most promising open target is an exact
criterion for when the corpus-derived vocabulary is complete enough that
reference-free segmentation is both faithful and compact.
