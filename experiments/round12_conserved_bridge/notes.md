# Round-12 lane B2 (`conservation-bridge`) — microscopic vs table-relative conservation

**Status labels:** `proved` (exact structural argument and/or exhaustive exact finite
check inside the declared caps), `independently reproduced`, `numerically supported`,
`conjectural`, `refuted`. All arithmetic in this lane is exact integer, GF(2), GF(p),
or rational (`fractions.Fraction`) arithmetic plus SHA-256 on declared finite
rings/tables. No floating point, random sampling, or wall-clock dependence is used.
Bounded scans/caps are finite statements and never imply asymptotic or unbounded
results.

## 0. Reproduction and owned files

```bash
python3 -m experiments.round12_conserved_bridge.run_all
python3 -m pytest -q tests/test_round12_conserved_bridge.py
```

`run_all` writes `data/results.json` (about 0.3 MB) and `manifest.json` in about
23 s on the development machine and modifies no file outside this lane.

Owned files:

- `experiments/round12_conserved_bridge/core.py` — exact ECA ring/open primitives,
  exact GF(2)/GF(p)/Q linear algebra, coboundary and de Bruijn transfer-graph local
  additive-charge solvers, staggered/open-block solvers, raw-spin linear-invariant
  search, SHA-256 helpers.
- `experiments/round12_conserved_bridge/analysis.py` — data-only parsing of committed
  Round-11/Stage-A JSON with SHA-256 verification, table charge re-derivation,
  species-template microscopic charge maps, independent micro replay, bridge and
  obstruction checks, Klobas–Prosen and Sausedo–Solorio full-text audits, and the
  exact transcribed Sausedo–Solorio Tables 2/3/4 and Eq. (3) data.
- `experiments/round12_conserved_bridge/run_all.py` — deterministic driver writing
  `data/results.json` and `manifest.json`.
- `experiments/round12_conserved_bridge/notes.md`, `claims.tsv`;
  `tests/test_round12_conserved_bridge.py`.

No sibling-lane module is imported. Committed JSON files are parsed as data only.

## 1. Conventions, inputs and declared caps

Canonical conventions carried from `ROUND11_BRIEF.md` / `ROUND12_BRIEF.md`:

- ECA rule `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`.
- Ring: cell `i` is bit `i`, cell 0 leftmost; neighbours `i-1,i+1 mod N`;
  `shift_s(w)[i] = w[(i-s) mod p]` (patterns move right for `s>0`).
- Open blocks: cells `0..N-1` with zero padding outside.
- Window convention for local densities: the k-site window `(x_i,...,x_{i+k-1})` is
  encoded as an integer with `x_i` as the most significant bit.
- Translation-invariant local additive density:
  `Q_phi(x) = sum_i phi(x_i..x_{i+k-1})` on a ring. Trivial densities are the
  constant density (`Q = c*N`) and total differences `g(prefix)-g(suffix)`
  (`Q = 0`).
- Staggered (sublattice-alternating) local additive density on an even ring:
  `Q_phi(x) = sum_i (-1)^i phi(x_i..x_{i+k-1})`. Trivial staggered densities are
  the constant density (`sum_i (-1)^i = 0`) and `g(prefix)+g(suffix)` (`Q = 0`).
- Resolved collision table charge: exact rational nullspace of the count
  stoichiometry `n_out(e,s)-n_in(e,s)=0` over the resolved entries plus controls;
  the count+moment system adds the same equations weighted by exact rational lab
  velocities `v_s = e_s/q_s`. Unresolved entries are excluded and counted.
- Species template defect charge for a local density phi:
  `delta_s(phi) = Q_phi(B XOR D_{s,phase,anchor}) - Q_phi(B)` on the periodic
  background `B_0 = words[0]` and the declared shape/anchor alignment.

Input provenance (SHA-256 recomputed and verified at run time):

- `experiments/round11_collisions/data/results.json`
  `4cd1bf1530e7d86575ef5f0234bcbd16c8203a7379ada38b2e6d38f5b3b34ccf`
- `experiments/round11_conserved/data/results.json`
  `092943312117ab09367a2f944d2fd83a8fd2a7974466a2d247dee886dfa4c948`
- `experiments/round11_rule110_catalog/data/results.json`
  `703593824e60494a85243857de4c2d44532ffee9ced1e47f48ad33f2ef0d4891`
- `experiments/round12_closure_model/data/results.json`
  `69961d93000549f50bb2910dc4fc14e50f2df69bd497e66e4dec90de9b6888bb`
- `experiments/round12_bench/data/results.json`
  `da7a5f0f6c152f17d63e9096bdbe8542340ae789217963a6ea0d8d2dcfb6b496`
- `ROUND12_BRIEF.md`, `LANE_BOARD_ROUND12.md`, `ROUND11_BRIEF.md`,
  `sources/round11_sources.md` (hashes in `results.json.input_provenance`).
- Stage-A availability: at lane start (pre-integration worktree) `round12_closure_model`
  and `round12_bench` were present while `round12_rule110_closure` and
  `round12_panel_closure` were absent (historical snapshot in
  `input_provenance.stage_a_artifacts.absent_at_lane_start`); after integration all
  Stage-A lanes are present (`absent_in_this_worktree = []`). The closure-model
  committed conservation validation is cross-checked as data (`rank 7, nullity 3`,
  basis equality, 1002/0 checks).

Declared caps (machine-readable copy in `data/results.json["caps"]` and
`manifest.json["parameters"]`):

| search | rules | caps |
|---|---|---|
| raw-spin linear functionals over GF(2),GF(3),GF(5),GF(7),Q | 184,54,110,90,102,170,0,255 | rings n=3..12; 65,472 state enumerations total |
| translation-invariant Q local additive densities | target 184,54,110 | support k=1..8 exact Q; modular rank certificate at k=7,8 (prime 1,000,000,007) |
| same | controls 90,102,170,0,255 | support k=1..6 exact Q |
| coboundary cross-check | all 8 panel rules | target k<=5, controls k<=4; 35/35 agree |
| direct finite-ring local densities | 54,110,184 | N=10, k=1..4; 12/12 agree |
| staggered Q local additive densities | target 184,54,110; controls 90,102,170,0,255 | target k<=6, controls k<=4; even rings, ring cross-check N=8 k<=3 |
| open-block local additive densities | 184,54,110 | n=4,6,8, k<=3 |
| Rule-184 exhaustive ring/open | 184 | n=1..12, 8,190 states each |
| Rule-184 superposition scan | 184 alternating | all states N=2,4,6,8,10; 7 times each (1,364 states, 9,548 state-time checks) |
| table linear algebra | Rule-110/54/184 tables | all resolved entries + controls; 210 Rule-110 unresolved entries excluded and listed |
| species-template charge maps | 110,54,184-alt,184-zero | support k=1..6 (184: k=1..4) |
| independent micro replays | selected committed entries | 10 selected entries + adjacent-cluster replay; all SHA-256 checked |

## 2. Microscopic invariant searches (exact)

### 2.1 Raw-spin linear functionals over GF(p) and Q

For a raw-spin linear functional `a.x = sum_i a_i x_i` over a field, conservation on
all binary ring states is equivalent to `a` being orthogonal to the span of the
integer difference rows `F(x)-x` (integer subtraction, not XOR for p>2/Q).
Exact nullities over GF(2), GF(3), GF(5), GF(7), and Q for n=3..12:

| rule | GF(2) nullity | GF(3/5/7) and Q nullity |
|---|---|---|
| 184 | 1 at every n | 1 at every n (all-ones functional; particle-number corollary) |
| 170 | 1 at every n | 1 at every n (total parity; proved via shift equation) |
| 90 | 2 iff `3|n`, else 0 | 0 (proved via `a_{j-1}+a_j+a_{j+1}=0`) |
| 102 | 0 | 0 (proved: `F(x)-x = S^{-1}x` forces `a=0`) |
| 54 | 2 only at n=4, else 0 | 0 at every n; the n=4 even/odd parity pair is GF(2)-only |
| 110 | 0 | 0 |
| 0, 255 | 0 | 0 |

The additive-rule statements (90/102/170) are proved structurally; the nonlinear
rules (54/110/184,0,255) are exact finite checks for the declared n cap.

### 2.2 Translation-invariant Q local additive densities and de Bruijn transfer graph

For fixed support k, the de Bruijn transfer graph has nodes `(k+1)`-bit windows and
`2^(k+2)` directed edges; the local change
`H_phi(w) = phi(F(w_0..w_2),...,F(w_{k-1}..w_{k+1})) - phi(w_1..w_k)` telescopes on
every ring iff it is a potential difference `G(suffix)-G(prefix)`. A spanning tree
of the graph leaves `E-V+1 = 2^(k+1)+1` non-tree edge constraints on the `2^k`
density values; their exact Q nullspace is quotiented by the trivial subspace.

Exact nontrivial dimensions (support k):

| rule | k=1..8 (target) / k=1..6 (controls) |
|---|---|
| 184 | `1,1,1,1,1,1,1,1` (particle-number density) |
| 54 | `0,0,0,0,0,0,0,0` |
| 110 | `0,0,0,0,0,0,0,0` |
| 170 | `1,2,4,8,16,32` (`2^(k-1)`, every translation-invariant density conserved by a pure shift) |
| 90, 102, 0, 255 | all `0` for k=1..6 |

For ECA54 and ECA110 at k=7 and k=8 the modular rank at prime 1,000,000,007 equals
`2^k - trivial_dim` (64/64 and 128/128), which forces `rank_Q` to that exact
maximum (since `rank_mod <= rank_Q <= 2^k-triv`) and hence proves nontrivial Q
dimension 0 at those supports, not merely a finite-ring observation. Cross-checks:
35/35 direct-coboundary systems agree; 12/12 direct ring systems at N=10, k<=4
agree.

### 2.3 Staggered and open-block searches

- **Staggered additive densities** (`Q = sum_i (-1)^i phi(...)` on even rings;
  condition `H_phi(w)=G(suffix)+G(prefix)`): every nontrivial dimension is 0 for
  Rules 184,54,110 at support k<=6 and for 90,102,170,0,255 at k<=4; N=8 ring
  cross-check 9/9 agree. This checks whether the staggered 3-state RCA54 charge
  structure could descend to binary ECA54 raw spins; it does not.
- **Open-block local additive densities** (zero-padded): for Rules 184,54,110 at
  n=4,6,8 and k<=3, the only exact conserved local density is the constant density
  (27/27 checks). Particle density is not open-conserved: Rule 184 loses
  `P(F(x)) = P(x) - x_{N-1}` (8,190 open states checked, 0 failures; witness
  n=4 `0001 -> 0000`, 1 -> 0 particles), and Rule 170 loses `P(F(x)) = P(x) - x_0`
  (8,190 checks, 0 failures; witness `1000 -> 0000`).

### 2.4 Explicit current representations

- Rule 184: local current `j_i = x_i(1-x_{i+1})` satisfies the exact local identity
  `f_184(l,c,h)-c = l(1-c) - c(1-h)` (8/8 triple checks) and
  `x_i' - x_i = j_{i-1}-j_i`; summing on a ring gives `P(F(x))=P(x)` (8,190 ring
  states n=1..12, 0 failures), on an open block gives the right-boundary loss
  `-x_{N-1}` (8,190 states, 0 failures).
- Rule 170: `j_i = -x_{i+1}` satisfies `x_i'-x_i = j_{i-1}-j_i` (included in the
  8 local identity checks) and the open left-boundary loss `-x_0`.

### 2.5 Naive total-ones and non-injectivity witnesses

- Total ones is not microscopically conserved by ECA54 (N=4 `1000 -> 1101`,
  1 -> 3 ones) or ECA110 (N=4 `1000 -> 1001`, 1 -> 2 ones); Rule 184 has no such
  witness for n=4..8 (proved conserved on rings).
- Binary ECA54 is non-injective: minimal declared n>=3 witness `n=3`, `100` and
  `010` both map to `111`; ECA110 witness `110,101 -> 111` at n=3; Rule 184 witness
  `1010,0110 -> 0101` at n=4. In contrast the 3-state RCA54 model of Klobas–Prosen
  is reversible.

## 3. Microscopic-to-particle bridges

### 3.1 Rule 184: exact particle-number bridge (proved)

On a ring with the alternating background `p=2, s=1`, flipping a background `0` to
`1` adds one particle (`+1`) and flipping a `1` to `0` removes one (`-1`). Every
recorded alignment of `R184-S01` has defect charge `+1` and every alignment of
`R184-S02` has `-1` (alignment-independent). Under exact ring boundaries and
disjoint aligned templates, microscopic `P=sum_i x_i` conservation gives exactly
`P(x)-P(B)=n_S01-n_S02`, the table signed count.

Checks:

- table-mediated bridge on all 5 testable Rule-184 alternating entries: 5 checks,
  0 failures;
- selected replays `R184-00001`, `R184-00002` reproduce all committed SHA-256
  hashes, constant ones, and matching defect-cell accounting (0 failures);
- exhaustive bounded superposition scan: every ring state at N=2,4,6,8,10
  (1,364 states; 7 times each = 9,548 state-time checks) has
  `P(x_t)-P(B_t) = n_S01 - n_S02` and constant residual over time (0 failures).

Rule-184 zero-background branch: single-car species charge `+1`; control replay and
adjacent-cluster replay (`N=61`, `T=12`) match all committed hashes/supports and
conserve two particles at every step.

### 3.2 Rule 54: table charge and literature comparison

Re-derived resolved table (10 collisions + 6 controls = 16 testable entries, 4
species `R54-N01,R54-S01,R54-S02,R54-S03`; committed comparison matches):
count rank 3 / nullity 1 with basis `[1,0,1,0]` (N01+S02); count+velocity nullity
1; GF(2) nullity 2 with one torsion-only vector `[1,1,0,1]` that does not lift to
Q; GF(3/5/7) nullity 1. Species number changes are alignment-constant (`S01 +2`,
`S02 0`, `S03 +2`; `N01` has no recorded alignment).

Microscopic comparison:

- No nontrivial Q translation-invariant local additive density at support k<=8, no
  nontrivial staggered density at k<=6, no GF(p)/Q raw-spin linear invariant for
  n=3..12 (only n=4 GF(2)-only parity pair), and total ones changes (witness
  `1000 -> 1101`).
- **Prior exact charges (source-audited):** Klobas–Prosen 2022 (`R11-S12`,
  arXiv:2109.01644v2) find three local charges `Q1,Q2,Q3` (Eqs. 24/25) in a pair of
  time-reversible **3-state** staggered models (vacancy + two particle flavours)
  that reproduce Rule 54 RCA (rule code 250R). `Q1=sum_j (-1)^j([00]+[11]+[22])`,
  `Q2=sum_j [12]_j`, `Q3=sum_j [21]_j`, with densities supported on 3 adjacent
  sites because of staggering. Prosen 2021/2023/2026 and Paletta–Prosen 2026
  (`R11-S13`–`R11-S16`) concern deformed/quantized 3-state IRF models and support
  towers/6-site charges; Inoue–Kuniba–Takagi 2012 (`R11-S19`) concern box-ball
  soliton numbers.
- **Exact comparison/refutation:** binary ECA54 has 2 states, synchronous radius-1
  update, and is non-injective (`100,010 -> 111` at n=3); it is not the reversible
  3-state staggered RCA54. Restricting the Klobas–Prosen 3-state formulas to binary
  states gives `Q2=Q3=0` and `Q1 = sum_j (-1)^j (1 - (x_j xor x_{j+1}))`; `Q1`
  changes `2 -> 0` on N=6 `110000 -> 001001` (exact counterexample), so `Q1` is not
  conserved by binary ECA54. The 3-state charges cannot be imported as binary
  raw-spin invariants.
- **Species-charge map test:** on the three aligned species `S01,S02,S03` the
  restricted table charge `[0,1,0]` can be fitted by an alignment-independent local
  density at k=3,4, but it is not conserved microscopically and the charge weight
  `+1` on `R54-N01` cannot be tested because `N01` has no recorded alignment/phase.
- Therefore Rule-54 table charge is **table-relative only**; no microscopic
  additive/staggered/linear bridge exists in the declared caps.

### 3.3 Rule 110: resolved-table obstruction (all caps)

Re-derived resolved table (334 resolved collisions + 19 controls = 353 testable
entries; 10 species `N01,N02,N03,S01,S03..S08`; 210 unresolved entries excluded and
listed; committed comparison matches): count rank 7 / nullity 3, count+moment rank
10 / nullity 0; GF(2/3/5/7) nullity 3, all GF(2) basis vectors lift to Q. Committed
basis vectors satisfy all 353 rows (1,059/0 verification checks; 1,081/0 including
all datasets).

Obstruction evidence:

1. No microscopic invariant in caps: no nontrivial Q translation-invariant local
   additive density at support k<=8 (modular certificates at k=7,8), no nontrivial
   staggered density at k<=6, no GF(2/3/5/7)/Q raw-spin linear invariant for
   n=3..12, total ones changes (N=4 `1000 -> 1001`, 1 -> 2; selected replay
   `R110-00001` 558 -> 561, `R110-00113` 561 -> 560; hashes match).
2. Species-template map: all 10 table species have alignments. Alignment-independent
   local densities modulo trivial have dimension 0 for k=1..4, 1 at k=5, 4 at k=6;
   their species-charge image rank is **0** for every k<=6 — no alignment-independent
   local additive density assigns a nonzero charge to the species templates. At
   k>=4 unconstrained local densities can fit the three count-basis vectors (rank
   8 at k=4, 9 at k=6), but those fits are alignment-dependent and not conserved;
   under alignment constraints none is solvable for any k<=6.
3. Velocity-moment obstruction: the three count basis vectors violate the
   velocity-weighted equations on 56, 56, and 278 of 353 testable entries
   respectively (first witnesses `R110-00001`, `R110-00057`, `R110-00001`);
   count+moment nullity is 0.
4. Unresolved extension failure: if the 210 unresolved outgoing residuals are
   naively assigned zero charge, the three basis vectors fail on 168, 42, and 210
   unresolved entries respectively (first witnesses `R110-00137`, `R110-00503`,
   `R110-00137`). Composition experiment 5 emits unregistered
   `EMERGENT(q=7,e=0,w=46)`; the other 4/5 compositions conserve all 3 count basis
   vectors (12/12 checks).
5. Species `R110-S02` (`q=30,e=-8,w=31`) is discovered but excluded from the
   collision table by the declared cap and has no table-charge weight.

Therefore the Round-11 three-dimensional resolved-table count charge space has **no
microscopic additive or linear lift** within caps; its only defensible status is an
exact algebraic consequence of the 334 resolved table rows. Explicit counterexamples
outside the resolved table (naive zero extension, unregistered emergent, small-ring
total-ones changes) are recorded in `results.json`.

## 4. Sausedo-Solorio (2010) full-text access and audit

**Access resolved.** Round-11 `R11-S10` and Round-13 `R13-S09` had abstract/metadata
only. This lane obtained the full 12-page PDF from the UAEH institutional repository
URL recorded as the OpenAlex `raw_source_name` field:

`https://www.uaeh.edu.mx/investigacion/productos/5158/ijmpc2010.pdf`

HTTP 200, 551,524 bytes, PDF SHA-256
`91da2a83cdd11a029aec779333cd23bb076b5b578904eefc03c33e24ebca41cd`. Tables 2, 3, 4
and Eqs. (1)–(3) were read and transcribed exactly into `analysis.py`
(`SAUSEDO_TABLE2_RELATIONS`, `SAUSEDO_TABLE3`, `SAUSEDO_EXTRA_VALUES`,
`SAUSEDO_TABLE4_DISPLACEMENTS`).

**Exact content.** 14 gliders `M = {A,B,Bbar,Bbar8,C1,C2,C3,D1,D2,E,Ebar,F,G,H}`
plus `E2=-5`, `G2=-8`; `ξ_Φ=0`; Table 3 values:
`A=2, B=-2, Bbar=-2, Bbar8=-1, C1=3, C2=1, C3=-1, D1=-1, D2=-3, E=-3, Ebar=-7,
F=5, G=-6, H=-1`. Production relations `μi⊕μj→products` (83 entries) are asserted
to yield `ξ_i+ξ_j = sum ξ_products`; 3 named collisions
(`A⊕F→4B+C2`, `E⊕G→F`, `Ebar⊕G→4A+Ebar`) are assigned an extra structure constant
`α=14` in Eq. (3) with explicit signs. The paper states a trial-and-error solution,
an infinite family, the self-consistency constraint `ξ_A+ξ_B=0`, a geometric origin
as an ether displacement, and that no metric linking `(δx,δy)` to `ξ` is known.

**Exact verification of the printed tables (this lane).**

- Table 3 gives zero residual on **76/83** relations.
- The 3 Eq. (3) relations have residuals `+14, -14, -14`; with `α=14` and the
  stated signs they hold exactly.
- **Four additional relations not listed among the three α equations** have
  nonzero residuals for Table 3: `B⊕H→Ebar` (`+4`),
  `Bbar8⊕C1→A+2Ebar` (`+14`), `C1⊕G→3A+F` (`-14`),
  `C3⊕Ebar→2C1` (`-14`). Hence the statement that 80 relations are satisfied
  homogeneously and the remaining three only need `α` is **not** correct as printed.
- The 76 zero-residual relations have exact Q rank 15, nullity 1 with primitive
  generator exactly Table 3 (including `E2,G2`); `ξ_A+ξ_B=0` is automatic on that
  generator. The full 80 non-special relations have rank 16/nullity 0; the full
  83-equation system with `α` as an unknown has rank 17/nullity 0 (only the zero
  solution); the 76 consistent + 3 Eq. (3) relations with `α` have nullity 1 with
  generator `(Table 3, α=14)`. `E2`/`G2` checks `B+E=E2`, `B+G=G2`, and the Fig. 4
  example `C1+Bbar=2B+F` all hold.
- Using source-audited Martínez et al. 2007 Table 2 speeds
  (`arXiv:0706.3348v1`; `A=2/3, B=-1/2, C1=C2=C3=0, D1=D2=1/5, E=-4/15,
  Ebar=-4/15, F=-1/9, G=-1/3, H=-9/46`), Table 3 violates the velocity-weighted
  equations on **69/74** consistent relations where all velocities are known (the
  two `E2,G2` relations lack source-audited velocities and are excluded); adding
  the moment equations to the 76 consistent relations gives rank 16/nullity 0.

**Comparison with computed Round-11 table charges.**

- Structural difference: Sausedo–Solorio's printed system has a 1-dimensional
  homogeneous charge space on 16 constants (14 named gliders + `E2,G2`) with 7/83
  printed inconsistent relations; Round-11's resolved Rule-110 table has a
  3-dimensional count-only space on 10 species over 334 resolved rows. Both have
  count+moment nullity 0. They are different objects at different resolutions.
- Under a declared kinematic-class correspondence (`A`↔`q=3,e=2`; `C1,C2,C3`↔
  `q=7,e=0`; `B,Bbar,Bbar8` treated as speed `-1/2` family; `E`↔`q=15,e=-4`,
  `Ebar`↔`q=30,e=-8`) there are two exact table-charge combinations consistent with
  `A=+2` and the C multiset `{3,1,-1}`: `c=(3,-1,-2)` and `c=(-1,1,-2)` in Round-11
  basis order. Only `c=(-1,1,-2)` also matches two of the three B-family values
  (`S01=-2`, `N02=-1`), and it assigns `N01=-3` (`ξ_E=-3`), not `ξ_Ebar=-7`. A
  simultaneous match to `A=+2`, the C multiset, the B pair and `ξ_Ebar=-7` is
  impossible (`A` forces `c3=-2`; C forces `c1∈{3,1,-1}`; `Ebar` on `N01` forces
  `c1=-5`). The name-to-species mapping is **not** certified beyond `(q,e)`
  (Round-11 assigns no Cook/McIntosh labels; `Bbar/Bbar8` speed is an assumption;
  Matínez's `E` has minimal period 15 while `N01` has period 30), so the partial
  agreement/disagreement is explicitly labelled `conjectural` as a name
  identification and exact only for the stated kinematic-class calculation.

## 5. Negative and obstruction results (preserved)

- Rule 184: naive unsigned particle number fails both alternating-table collisions
  (2 -> 0); the signed defect count works and equals the microscopic residual.
  Open blocks lose one particle at the right boundary (`0001->0000`).
- Rule 54: naive net-mover count and lab velocity sum fail on 8/10 collision
  entries each (`naive_table_candidates.rule54`); the only Q table charge includes
  an alignment-less emergent species; no microscopic additive bridge; the 3-state
  Klobas–Prosen charges do not descend to binary ECA54 (`Q1` witness
  `110000->001001` at N=6); total ones changes (`1000->1101`).
- Rule 110: all three count-only table charges fail velocity moments (56/56/278 of
  353 entries); naive particle number fails 334/334 resolved collisions and naive
  lab velocity sum 278/334; their naive zero extension fails on 168/42/210
  unresolved entries; composition 5 has an unregistered emergent product; no
  microscopic additive/staggered/linear invariant exists in caps;
  alignment-independent local densities of support <=6 cannot represent nonzero
  species charges.
- Sausedo–Solorio: four unacknowledged inconsistent printed relations; 69/74
  velocity-moment violations; full 83+α system has no nonzero solution.

## 6. Limitations and open risks

- **Bounded caps.** Every absence statement is exact only inside declared finite
  caps: support k<=8 for Q translation-invariant densities (54/110, with exact
  k=7,8 modular rank certificates), k<=6 for staggered, raw-spin n<=12. Larger
  support, larger rings, or nonlinear/quasilocal invariants are not excluded.
- **Unresolved table entries.** 210/544 Rule-110 rows are unresolved residuals;
  count-only charges are certified only on the 334 resolved rows and could be
  violated by unresolved outgoing content. No phase-resolved outgoing data exist
  for them.
- **Name mapping.** Sausedo–Solorio uses Cook/McIntosh names; Round-11 discovered
  species are unlabeled. The `(q,e)` correspondence and `Bbar/Bbar8` speed are
  assumptions; exact agreement is only claimed at the kinematic-class level.
- **Printed-table errors.** The conclusion that four additional Sausedo–Solorio
  printed relations fail Table 3 is based on exact transcription of the PDF text
  and visual verification of Table 2/Table 3; if a different edition/erratum exists
  the residual list should be re-checked. No such erratum was found.
- **Strongest objection.** The only microscopic bridge here is the elementary
  Rule-184 particle-number/current identity; all Rule-110/54 table charges are
  finite linear-algebraic consequences of small tables and have no microscopic lift
  in caps. The Sausedo–Solorio value is a geometric ether-displacement charge on a
  larger, coarsely resolved glider set, not a microscopic additive invariant, and
  the printed data are partly inconsistent; it must not be presented as a physical
  conservation law or as an independently confirmed microscopic law.

## 7. Next step

Use the exact Rule-184 signed bridge where a microscopic particle-number residual is
needed; treat Rule-54/110 table charges only as table-relative hypotheses with the
resolved-subtable scope and unresolved exclusions explicit. Re-run the Sausedo
residual audit if an erratum/alternate printing is obtained; extend exact additive
searches only with declared support/ring caps and exact field certificates.
