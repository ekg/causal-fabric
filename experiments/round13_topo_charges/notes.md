# Round-13 lane A5 (`topo-charges`) — microscopic and topological conservation laws: phase-displacement charge, additive bridges and obstructions

**Status labels used:** `proved` (exact structural argument and/or exhaustive exact
finite check inside declared caps), `independently reproduced`, `numerically
supported`, `conjectural`, `refuted`. Everything in this lane is exact integer,
GF(2), GF(p), composite-modulus or rational (`fractions.Fraction`) arithmetic plus
SHA-256 on declared finite rings/tables. No floating point, sampling or wall-clock
dependence is used.

## 0. Reproduction and owned files

```bash
python3 -m experiments.round13_topo_charges.run_all
python3 -m pytest -q tests/test_round13_topo_charges.py
```

Owned files:

- `experiments/round13_topo_charges/core.py` — ECA ring/open primitives, background
  and phase-group algebra, exact piecewise two-domain/interface certificates,
  charge/gauge/lift algebra, GF(2)/Q/modular linear algebra, coboundary and
  de Bruijn transfer-graph charge tests.
- `experiments/round13_topo_charges/analysis.py` — data-only parsing of committed
  Round-11 collision/conservation JSON, independent re-derivation of table charge
  systems, phase-lock/template/bridge audits, Sausedo-Solorio access record.
- `experiments/round13_topo_charges/run_all.py` — deterministic driver writing
  `data/results.json` and `manifest.json`.
- `experiments/round13_topo_charges/notes.md`, `claims.tsv`,
  `tests/test_round13_topo_charges.py`.

Input provenance (recomputed at run time and recorded in `results.json`):
`experiments/round11_collisions/data/results.json` and
`experiments/round11_conserved/data/results.json` (SHA-256 in the manifest/results),
plus `ROUND13_BRIEF.md` and `ROUND11_BRIEF.md`.

## 1. Conventions and definitions

- **ECA rule:** `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`.
- **Ring:** cell `i` is bit `i`, cell 0 leftmost; neighbours `i-1, i+1 mod N`.
  Ring sizes are declared and multiples of the background spatial period `p`.
  Open blocks are zero-padded; the Rule-184 open loss formula is stated below.
- **Shift:** `shift_s(w)[i] = w[(i - s) mod p]` (pattern moves right for `s > 0`).
- **Pure-shift background:** periodic word `w` of minimal spatial period `p` with
  `F_R(w) = shift_s(w)`; reference trajectory
  `B_t[i] = w[(i - s t) mod p]` with temporal period `L = p / gcd(p, s)`.
- **Domain phase:** for a declared pure-shift background, a domain at time `t`
  with phase `phi in Z_p` has row `w[(i - s t + phi) mod p]`.
- **Morphism/interface:** a phase boundary `p: A -> B` separates left asymptotic
  domain phase `phi_A` from right asymptotic domain phase `phi_B` on a declared
  background orbit.
- **Charge:** `Q(p) = phi_right - phi_left (mod p)`.
- **Gauge/equivalence:** global spatial translation by `d` maps all phases
  `phi -> phi - d`; temporal-origin shift by `T` maps all phases
  `phi -> phi - s T`; renaming the reference word (`w -> shift_a(w)`) maps all
  phases `phi -> phi + a`. Hence absolute `phi` is gauge dependent and `Q` is
  gauge invariant. Reflection is not used (Round 11 refuted left-right reflection
  symmetry of Rule 110).
- **General periodic orbit:** for a cycle `B_0..B_{L-1}` of spatial period `p`,
  a phase is a coset in `(Z_L x Z_p)/H`, where `H` is the exact subgroup of
  spatiotemporal translates `(a,d)` fixing the cycle:
  `shift_d(B_{(t+a) mod L}) = B_t` for all `t`. A scalar mod-`p` charge requires
  the quotient to be isomorphic to `Z_p` (pure-shift case) or an additional
  declared homomorphism from the quotient group to `Z_p`.

## 2. Phase-displacement charge theorem, lifts and conditions

### 2.1 Endpoint-compatibility theorem (proved)

Let `p: A -> B` and `q: B -> C` be composable interfaces with a common
intermediate phase `B` in one declared phase coordinate. Then

`Q(q o p) = phi_C - phi_A = (phi_C - phi_B) + (phi_B - phi_A) = Q(q) + Q(p) (mod p)`.

This is an algebraic identity in the abelian phase-difference group. It implies
associativity, additivity for a concatenation `A_0 -> A_1 -> ... -> A_k`, and for
a closed loop (ring) `sum_j Q_j = phi_0 - phi_0 = 0 (mod p)` (telescoping). It is
an algebraic endpoint theorem; it is not a microscopic conservation law and
does not by itself obstruct physical domain-wall creation or annihilation.

Exact finite verification (`results.json: phase_charge_theory.exhaustive_charge_algebra`):
for every `p in {2,3,4,5,7,14}`, fix `phi_0 = 0` (global gauge) and enumerate all
closed phase sequences of length 2..5 and all triples. Total **45,739 checks,
0 failures**. Gauge invariance: exhaustive over all charge pairs and gauge
parameters gives 0 failures (Rule-110 p=14,s=10,L=7: 6,860 checks; Rule-184
p=2,s=1,L=2; Rule-54 pure-shift p=4,s=2,L=2).

### 2.2 Exact conditions for `Q` to be defined/conserved

`Q` is well defined when: (i) a background cycle and phase coordinate are
declared; (ii) the two adjacent domain phases are unambiguous (local/global
segmentation); (iii) both domains lie on that common orbit so their phases are
elements of one abelian group and endpoint compatibility holds. Under these
conditions `Q` is conserved mod `p` by telescoping/addivity. Conditions and
explicit failures:

1. **Phase ambiguity.** For the Rule-110 ether `00010011011111` (p=14), the
   minimal cyclic window length that determines a phase uniquely is
   `k* = 5`; at length 4 the word `1111` occurs at offsets 9 and 10. Exact
   interface counterexample: a row equal to `B_0` with one bit changed at site
   300 is exactly decomposed both as phase-2 interval `[300,302)` (charges 2,12)
   and phase-8 interval `[300,301)` (charges 8,6). Individual `Q` values are
   ambiguous; the loop total is 0 mod 14 in both representations.
2. **Non-compatible endpoints.** Backgrounds with different phase groups cannot
   compose: Rule-110 primary ether gives `Z_14` (H order 7); Rule-110 pure-shift
   `p=4,s=2` background (`1110`) gives `Z_4`; Rule-184 alternating `01` gives
   `Z_2`; Rule-54 pure-shift `p=4,s=2` (`1100`) gives `Z_4`. Charges in
   different groups cannot be added without a new declared bridge.
3. **Non-pure-shift orbit and incomplete scalar charge.** The Rule-54 Round-11
   ether cycle `['0001','1011','0100','1110']` (p=4,L=4) is not pure-shift;
   its symmetry subgroup is `H = {(0,0),(2,2)}`, quotient order 8 (`Z_4 x Z_2`),
   not `Z_4`. Phases `(a=1,d=0)` (row `1011`) and `(a=0,d=0)` (row `0001`) have
   the same naive spatial offset 0 but are inequivalent (and `(1,0)` is
   inequivalent to every temporal-phase-0 spatial translate). A scalar mod-4
   spatial difference is therefore incomplete.
4. **Dynamical segmentation failure.** Initial pure-phase domains need not stay
   pure-phase. On the Rule-54 pure-shift ether `1100` (p=4,s=2), a phase-1
   interval `[20,32)` fails exact two-phase piecewise decomposition already at
   `t=1` (recorded in `rule54_pure_shift_negative`). The theorem still holds
   whenever a phase decomposition is defined, but the two-interface model is not
   dynamically closed there.
5. **References:** conditions for general backgrounds require the phase quotient
   of §1; no scalar `mod p` charge is asserted without it.

### 2.3 Lifts to integers and winding (complement of the theorem)

For a closed loop of domain phases, raw representatives in `{0,...,p-1}` and
balanced representatives in `(-p/2, p/2]` (half-period tie positive) both sum to
a multiple of `p`; the quotient by `p` is a winding number. An explicit integer
lift of phases is the lifted walk (`lifted_phase_walk`): start with an integer
lift of `phi_0`, add the chosen lift of each increment, and obtain a closing
defect that is a multiple of `p`. The phase-fraction representative is
`phi/p` in `[0,1)` (`phase_fraction`); an interface position modulo `p` is a
positional anchor in the same phase coordinate, not a substitute for the phase
value. Neither integer lift is canonical under local rewrites or representative
changes:

- Rule-110 `[0,6]` pair: raw charges `6 + 8 = 14` (winding 1); balanced lifts
  `6 + (-6) = 0` (winding 0).
- Rule-110 three-domain static row with phases `0 -> 6 -> 10 -> 0`: charges
  `6 + 4 + 4 = 14` and balanced sum also `14` (winding 1): even the balanced
  convention can wind around a multi-domain loop.
- Rule-184 alternating phase pair: charges `1 + 1 = 2` mod 2; both `+1` and `-1`
  represent the same class, illustrating tie/representative non-canonicity.

Only `Q mod p` (and the quotient-group class in the general case) is
gauge-invariant; an integer-valued topological charge is not conserved without
an additional declared unwrapping/lift convention.

## 3. Domain-wall and interface witnesses (exact, finite-horizon)

### 3.1 Rule-110 ring-1120 `[281,302)` phase-6 witness (proved for t<=420)

Background verified: `w=00010011011111`, p=14, `F(w)=shift_10(w)`, L=7, phase
formula 7/7 checks. Ring size 1120 (=14*80), initial interval `[281,302)`
replaced by `w[(i+6) mod 14]`. For every `t=0..420` the row is *exactly* a
two-domain piecewise background with left/right phase 0 and middle phase 6:

- left exclusive boundary `a(t) = 281 - ceil(t/2)` is a valid boundary at every
  `t=0..420` (0 failures); engine `(q,e)=(2,-1)`, velocity `-1/2`,
  `a(t+2)=a(t)-1`;
- right exclusive boundary `b(t) = 303 + 2*floor(t/3) + offset[t mod 3]`,
  `offset=[0,-1,1]`, is the unique valid boundary at every t (0 failures);
  engine `(q,e)=(3,2)`, velocity `+2/3`, `b(t+3)=b(t)+2`;
- differing-cell counts relative to the reference phase: `11, 67, 123, 179,
  235, 291` at `t=0,84,168,252,336,420` (exact match);
- interface charges: left `Q=6-0=6`, right `Q=0-6=8 mod 14`, sum `0 mod 14`;
  balanced representatives `6,-6`; raw lift sum 14 (winding 1);
- ether-frame residues `(e - 10q) mod 14`: left `7`, right `0`. Thus the
  ether-frame residue is not the topological charge: the right interface has
  residue 0 yet charge 8.

### 3.2 Rule-184 alternating ether domain wall (proved for declared ring)

Ring 80, background `01` (p=2,s=1,L=2), interval `[30,40)` set to phase 1.
For `t=0..19` exact two-domain piecewise decomposition with `a=30-t`,
`b=40+t` (20/20 checks, 0 failures); interface charges `+1` and `-1=1 mod 2`,
sum 0 mod 2; total particle number `P=40` equals the background count and is
conserved at every checked step `t=0..40` (41/41).

### 3.3 Rule-110 single-bit dynamical nucleation (finite horizon)

Start from `B_0` with the single cell 500 flipped (`1 -> 0`; the phase-6 bit
there): a localized same-phase perturbation of total topological charge 0. At
`t=50,100,200,420` the exact longest phase-12 cellwise run is
`[477,533]`, `[450,568]`, `[400,633]`, `[290,783]` (lengths 57, 119, 234, 494),
with only 2,1,1,1 transition cells outside the run not matching phase 0. The
nucleated phase-12 domain pair has charges `12` and `2 mod 14`, sum `0 mod 14`
(raw lift sum 14; balanced sum 0). This is a bounded finite-horizon certificate,
not an unbounded growth theorem.

### 3.4 Static three-domain telescoping

Ring 210 (multiple of 14), segments `[0,70) phase 0`, `[70,140) phase 6`,
`[140,210) phase 10`: 210/210 cell checks, 0 failures; interface charges
`[6,4,4]`, sum `0 mod 14`, raw/balanced sums 14 (winding 1).

## 4. Round-11 collision-table charges and microscopic invariants

### 4.1 Independent table re-derivation

From committed `experiments/round11_collisions/data/results.json` only (no
cross-lane code import), testable entries = all resolved collision entries
(`annihilation` + `emergent_resolved`) plus negative controls:

| dataset | testable entries (collisions+controls) | species | count rank/nullity | count+moment nullity | mod nullities |
|---|---:|---:|---|---:|---|
| Rule 110 | 353 (334+19) | 10 | 7 / **3** | **0** | mod 2,3,5,7 all 3 |
| Rule 54 | 16 (10+6) | 4 | 3 / **1** | **1** | mod 2: 2; mod 3,5,7: 1 |
| Rule 184 alternating | 5 (2+3) | 2 | 1 / **1** | **0** | all 1 |
| Rule 184 zero | 1 (0+1) | 1 | 0 / **1** | **1** | all 1 |

Rule-110 basis in species order
`[N01,N02,N03,S01,S03,S04,S05,S06,S07,S08]`:
`[1,0,0,0,1,0,0,0,0,0]`, `[0,1,1,0,0,1,0,0,0,0]`,
`[1,1,-1,1,0,0,-1,-1,-1,-1]`. Verified on all 353 entries ×3 = 1,059 exact
checks, 0 failures; all three Round-11 recorded basis vectors mapped to this
order pass 1,059 checks, 0 failures; spans match over Q.

### 4.2 Comparison with topological charge and candidate attributes

- **Topological charge on localized species is zero.** Every table species is a
  finite-support rigid defect on the declared background; its left and right
  asymptotes are the same vacuum phase, so `Q = 0 mod p` identically. The
  topological charge is an interface charge, not a localized-particle charge.
- **Rule-110 mod-14 table charge module.** By CRT (`Z_14 = Z_2 x Z_7`), the
  count-only solution module has size `2^3 * 7^3 = 2744`; the three integer
  rational basis vectors have rank 3 mod 2 and rank 3 mod 7, hence their `Z_14`
  span also has size 2744. **Every** `Z_14` species-count table charge is a
  `Z_14` combination of the three rational count-only charges; no extra
  mod-14/topological table charge exists.
- **Rule-54 mod-4 charge module.** Brute force gives 8 solutions mod 4, while
  the `Z_4` span of the rational charge `[1,0,1,0]` has size 4; the extra
  solutions (e.g. `[0,2,2,2]` and shifts) are composite-modulus torsion not
  spanned by the rational basis. Even this extra torsion has no microscopic
  bridge (see §4.4).
- **Width mod p is not a table charge.** `defect_width mod 14` fails 334/353
  Rule-110 entries and width mod 4 fails 8/16 Rule-54 entries; for Rule-184
  alternating both species have width 1, so width mod 2 is trivial/vacuous.
- **Phase-lock audit.** For pure-shift backgrounds all species have
  `(e - s q) mod p = 0`: 10/10 Rule-110 table species, 2/2 Rule-184 alternating,
  1 Rule-184 zero; the ether-residue sum candidate is vacuous. The general
  criterion `(q mod L, -e mod p) in H` (which reduces exactly to
  `e == s q mod p` for pure-shift H) classifies Rule-54-table species: `R54-S02`
  and `R54-N01` are locked, `R54-S01` and `R54-S03` are not.
- **Alignment-template defect numbers.** Reconstructed from species shapes and
  alignments against `B_0`: Rule-110 changes are alignment-dependent for every
  species (e.g. S05/S06/S07/S08 values `{1,3}`, S01 `{0,1,3}`; S02 `{-6,...,8}`),
  so no species-level defect-number charge is well defined; Rule-54 known species
  give constant `S01:+2, S02:0, S03:+2` but `R54-N01` has no recorded alignments
  and total ones is not conserved (`1000 -> 1101`, 1 -> 3 ones). Rule-184
  alternating gives constant `S01:+1, S02:-1`.

### 4.3 Microscopic additive/linear invariant searches (exact, bounded)

- **GF(2)-linear raw-spin invariants**, rings `n=3..12` (exhaustive `2^n` states):
  Rule 184 nullity 1 for all `n`; Rule 54 nullity 0 except `n=4` (nullity 2:
  even/odd parity artifact); Rule 110 nullity 0 for all `n=3..12`.
- **Q-valued local additive densities** via exact coboundary system support
  `k=1..6`: Rule 184 nontrivial dimension 1 for every k (particle-number
  density); Rule 54 and Rule 110 nontrivial dimension 0 for every k.
  Direct ring cross-check `N=8, k=1..3` matches coboundary dimensions in 9/9
  checks, 0 failures.
- **de Bruijn transfer-graph certificates:** for a candidate density, the local
  change weight `H_phi` must be a gradient on the `(k+1)`-bit de Bruijn graph
  (strongly connected). Rule-184 basis densities at k=1,2,3 have consistent
  potentials (0 gradient failures); negative last-site densities for Rules 54
  and 110 at k=1,2,3 are inconsistent (4,8,... gradient failures recorded).
- **Rule-184 particle number (proved):** local identity
  `f_184(l,c,h)-c = l - l*c + c*h - c` (8/8 checks); ring states `n=1..12`
  (8,190 states, 0 failures); open zero-padded states (8,190 states, 0 failures)
  with `P(F(x)) = P(x) - x_{N-1}`; exact open loss witness `n=4, 0001 -> 0000`.
- **Negative witnesses:** total ones is not conserved for Rule 110
  (`n=4, 1000 -> 1001`) or Rule 54 (`n=4, 1000 -> 1101`), and no nonzero
  microscopic Q/GF(2) additive invariant exists in declared caps for either.

### 4.4 Exact bridges and obstructions

- **Rule-184 bridge (proved under explicit hypotheses).** Alternating background
  has `N/2` ones; flipping a background 0 adds `+1`, flipping a 1 adds `-1`.
  Every alignment gives `R184-S01:+1` and `R184-S02:-1`; the table signed charge
  `[1,-1]` is exactly `P(X)-P(B) = n_S01 - n_S02`. Verified on all 5 testable
  entries (2 collisions + 3 controls), 0 failures; zero-background single-car
  charge `+1` verified on its 1 testable entry. This bridge uses microscopic
  particle-number conservation, **not** the phase-displacement charge; the two
  invariants must not be conflated.
- **Rule-110 obstruction.** Count-only basis nullity 3 but count+moment nullity
  0; no microscopic Q/GF(2) invariant in caps; alignment-template defect numbers
  alignment-dependent; total ones changes. The table charges are table-relative
  finite-table consequences only; the nonzero topological interface charge
  (ring-1120 witness) is invisible on localized table species. 210 unresolved
  table entries are excluded and could invalidate count-only charges.
- **Rule-54 obstruction.** Rational charge `[1,0,1,0]` (plus mod-2 torsion
  `[1,1,0,1]` and extra mod-4 torsion) is table-relative; no microscopic
  additive/linear bridge in caps; total ones changes; Round-11 ether phase group
  is not cyclic of order 4; pure-shift Rule-54 ether domain walls fail exact
  two-phase segmentation at t=1.

## 5. Sausedo-Solorio 2010 full-text status

Attempted full-text access for DOI `10.1142/S0129183110015579`:

- Crossref API returned metadata + abstract only (per-glider value and binary
  collision sum equation; no full text);
- DOI redirected (HTTP 302) to World Scientific; the article page returned a
  Cloudflare challenge ("Just a moment..."), no text;
- Unpaywall: `is_oa=false`, `oa_status=closed`, no OA locations;
- Semantic Scholar: `openAccessPdf.status=CLOSED`, abstract elided by publisher;
- arXiv API title search: 0 entries.

**Reading status preserved:** abstract-only (as in Round-11 `R11-S10`). Exact
per-glider values, exact equation, phase/separation scope, and whether the
equation is proved or empirically fitted remain unverified. No agreement or
disagreement with our computed charges is claimed.

## 6. Limitations and open risks

- Every CA witness is exact only for its declared ring/horizon; the ring-1120
  piecewise certificate covers `t<=420`, the nucleation observation only the
  declared times up to 420, and no unbounded growth/absence claim follows.
- Negative microscopic searches are bounded (`n<=12`, support `k<=6`) and do
  not prove unbounded absence of additive/linear invariants or other observables.
- Rule-110 table claims cover the 334 resolved entries + 19 controls; 210
  unresolved entries are excluded. The three count-only charges fail velocity
  moments and are not claimed as physical conserved quantities.
- The Rule-54 mod-4 torsion analysis is exact for the 4-species table but is not a
  general cohomology classification.
- The Sausedo-Solorio full text remains unavailable; no exact comparison is
  possible.
- Strongest objection: the phase-displacement charge is algebraically trivial
  (telescoping) whenever domains are defined; its content is the exact
  definition/gauge/conditions, the explicit ambiguity/incompatibility/dynamical
  failures, and the clean separation from microscopic particle-number bridges.

## 7. Next steps

- Supply the resolved Rule-110 table with outgoing phases/anchors and the 210
  unresolved entries, then test any phase-resolved or Sausedo-Solorio values
  against the exact table module.
- If full text of R11-S10 becomes available, compare its per-glider values with
  the 3-dimensional count-only basis and test whether it uses phase/alignment
  data or a different species ordering.
- Feed the exact conditions/counterexamples to the formalisation and adversarial
  lanes; in particular, test the Rule-54 non-pure-shift quotient and the
  ambiguity witness under alternative phase conventions.
