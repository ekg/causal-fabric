# Round-13 lane A4 (`closure-theory` / `experiments/round13_closure_theory`) — formal definitions, closure/hierarchy/breakdown theorems, obstructions and exact finite certificates

**Status labels:** `proved` (complete argument below and/or exhaustive exact finite
verification inside the declared caps), `independently reproduced`, `numerically
supported` (none used here), `conjectural` (only where explicitly labelled),
`refuted` (explicit exact counterexample computed in this lane).

Everything in this lane is exact integer/Boolean/set arithmetic and SHA-256.
No floating point, no tolerance, no sampling except the one explicitly seeded
grammar sample (`n=4`, 2000 grammars, seed 1304) that is labelled supporting
evidence only.  Every bounded finite check is separated from the unbounded
statements it supports: the unbounded statements are proved analytically in
§3–§7; bounded scans are used only as finite instances, tightness witnesses or
counterexamples.

## 0. Reproduction and owned files

```bash
python3 -m experiments.round13_closure_theory.run_all
python3 -m pytest -q tests/test_round13_closure_theory.py
```

`run_all` takes about 1 s and writes only this lane's `data/results.json` and
`manifest.json`.

Owned files:

- `experiments/round13_closure_theory/ca.py` — exact ECA line/ring primitives
  (canonical convention `f_R(l,c,h) = (R >> (4*l+2*c+h)) & 1`, ring and
  zero-padded open line).
- `experiments/round13_closure_theory/core.py` — binary reaction grammars,
  closure operator, closure/totality certificates, stabilization theorem
  exhaustive checkers, tightness and cycle witnesses.
- `experiments/round13_closure_theory/hierarchy.py` — bounded-complexity
  obstruction, doubling schema, quotient collapse, finite vs infinite universe
  (finitary vs non-finitary) checks.
- `experiments/round13_closure_theory/grammar.py` — ground table vs schema,
  concatenation criterion, CNF pumping decision, fixed-point detection.
- `experiments/round13_closure_theory/decomposability.py` — decomposability /
  irreducibility criteria, non-unique factorization, cost counterexamples,
  Round-11 decomposition-record audit, additive/union dynamics.
- `experiments/round13_closure_theory/reproduction.py` — ECA one-step
  duplication scan, mass/multiplicity obstructions, bounded state space,
  nested self-construction.
- `experiments/round13_closure_theory/rule11_bridge.py` — committed Round-11
  tables parsed as data (no cross-lane code imports) with SHA-256 provenance.
- `experiments/round13_closure_theory/run_all.py`, `notes.md`, `claims.tsv`,
  `data/results.json`, `manifest.json`, `tests/test_round13_closure_theory.py`.

## 1. Canonical conventions and input provenance

- **ECA rule:** `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`.
- **Ring/line:** cell `i` is bit `i` of an integer; ring neighbours
  `(i-1) mod N`, `(i+1) mod N`; open line zero-padded outside the declared
  window `0..width-1`; declare `width` and `padding` with
  `padding >= horizon` so the light cone stays inside the window.  All ECA
  experiments in this lane use a width-12 window (decomposition dynamics,
  horizon 2) or a width-9 window (single-cell duplication scan, horizon up to
  3) with padding 4 and `padding >= horizon`, so the window boundary coincides
  with the zero-padded line on the light cone.
- **Species, signatures, grammars:** described in §2.  These are abstract
  objects; when applied to CA data, the species names and tables are exactly
  those of the committed Round-11 JSON files.
- **Arithmetic:** exact integers, Booleans, finite sets and SHA-256.

Committed inputs (read as data, hashes re-verified at run time and recorded in
`data/results.json["input_provenance"]`):

| path | sha256 |
|---|---|
| `experiments/round11_collisions/data/results.json` | `4cd1bf1530e7d86575ef5f0234bcbd16c8203a7379ada38b2e6d38f5b3b34ccf` |
| `experiments/round11_conserved/data/results.json` | `092943312117ab09367a2f944d2fd83a8fd2a7974466a2d247dee886dfa4c948` |
| `experiments/round11_simulator/data/results.json` | `11c38ecf3975efd85178c84cb6e12fcb34cf712136bc384d1f137c529439717e` |

## 2. Formal framework (definitions)

**D2.1 (species vocabulary and signatures).** A *species vocabulary* `V` is any
set of species names (finite or countably infinite).  A *signature map* is an
optional map `sig: V -> V_ph x V_ph`, where `V_ph` is a declared finite set of
vacuum phases; `sig(x) = (u, w)` names the endpoints of a morphism/defect.
Two species `a, b` are *endpoint-composable* iff `sig(a) = (u, v)` and
`sig(b) = (v, w)` for some `v` (i.e. `sig(a)[1] == sig(b)[0]`).

**D2.2 (declared binary reaction grammar).** A *binary reaction grammar*
`G = (R, sig, mu)` consists of a finite partial map `R` from ordered pairs
`(a, b)` to finite tuples of finite outcome multisets; a missing pair is
*undeclared*; the empty outcome multiset models annihilation.  `mu: V -> Z>=0`
is an optional declared complexity/size measure (e.g. minimal defect width or
word length).  The *support* of a pair is
`supp_products(a,b) = union { species in m : m in R(a,b) }`.

**D2.3 (closure operator).** For `P subset V`:
```
Phi_G(P) = P  union  union_{a,b in P} supp_products(a,b).
```
`Phi_G` is automatically *extensive* (`P subset Phi_G(P)`), *monotone*
(`P subset Q => Phi_G(P) subset Phi_G(Q)`), and *finitary*: each species in
`Phi_G(P)` is generated by at most two members of `P` through a fixed rule of
`G`.  The Round-13 iteration `P_{n+1} = P_n union union_{a,b in P_n} Products(a,b)`
is exactly `P_{n+1} = Phi_G(P_n)`.

**D2.4 (closure notions).** `P` is *product-closed* iff `Phi_G(P) = P`; it is
*total-closed* iff in addition every endpoint-composable pair `(a,b)` in `P`
(and, when products carry signatures, every product) is declared in `G`.
A *partial fixed point* is a fixed point of `Phi_G`; a *total closure* requires
totality as well.

**D2.5 (generative grammar kinds).** (i) A *ground reaction table* is a finite
grammar whose occurring species set `U_G` is finite.  (ii) A *finite schema* is
a finite program that generates rules/words by substitution (e.g. concatenation
`xy -> x.y`).  (iii) A *CNF schema* is a context-free grammar in Chomsky normal
form without epsilon/unit rules.  These are different mathematical objects; §5
separates their closure properties.

**D2.6 (decomposability).** Relative to `G` and `mu`, a species `x` is
*composite* if some declared rule `(a,b) -> m` has `x in m` with
`a, b != x` and `mu(a), mu(b) < mu(x)`; otherwise it is *irreducible*.  A
*weak/support* decomposition drops the strictness.  A *strictly non-unique*
factorization is a species with at least two distinct strict decompositions.

**D2.7 (dynamical decomposition).** On the zero-padded ECA line with declared
padding, a word `x` with disjoint support split `x = a | b` (`a,b` nonzero
bitmasks, `a & b = 0`) is *union-non-interacting to horizon T* iff
`F_R^t(x) = F_R^t(a) | F_R^t(b)` for all `0 <= t <= T`.  For GF(2)-linear
rules, *additive superposition* is instead `F_R^t(x) = F_R^t(a) XOR F_R^t(b)`.

**D2.8 (reproduction / self-construction).** (i) In a declared ECA line
model, an object `X` (a word on the declared background, up to translation) is
*duplicated in one step* if the evolved row contains two copies of `X`
separated by more than the interaction distance (radius 1, so distance `>= 2`).
(ii) In a finite reaction chemistry (multiset rewrites) with a declared
additive mass `m`, a rule is *mass-balanced* if input and output multisets have
equal total mass; `X` *self-reproduces* from initial multiset `M_0` if some
reachable multiset contains at least two copies of `X`.
(iii) *Self-constructing*: a rule from `X` plus declared resource emits both a
copy of `X` and a strictly larger declared composite having `X` as a declared
subobject.

**D2.9 (finite-universe closure operator on species sets).** A map
`Phi: 2^U -> 2^U` on a finite universe `|U| = n` is represented by a set map
on bitmasks; this is the abstract form used in the exhaustive checks of §3.

## 3. Finite-closure criterion and finite-universe stabilization

**T1.1 (finite closure criterion; proved).** Let `P` be finite and `G` a
declared binary grammar.  Then `P` is product-closed iff for every declared
rule `(a,b) -> m` with `a,b in P` every species of every `m` lies in `P`.  It
is total-closed iff additionally every endpoint-composable pair in `P` is
declared and every product species carries a declared signature.
*Proof.* `Phi_G(P) \ P` is exactly the union of outcome supports of rules whose
reactants lie in `P`; it is empty iff no such outcome lies outside `P`.  The
totality clause is the definition of totality.  Decided exactly by
`core.check_closed`, which returns either `closed=true` or explicit witness
records (`product_outside`, `missing_product`, `undeclared_signature`).

Finite instances: `{0->1, 1->2}` with rule `(0->1, 1->2) -> 0->2` is **not**
closed, witness `product_outside` species `0->2`; adding `0->2` gives a
total-closed set (`finite_closure.finite_phase_closure_example`,
`missing_composite_witness`).  Path-composition closure over 3 phases from the
two elementary morphisms `0->1, 1->2` stabilizes in 1 round to
`{0->1, 1->2, 0->2}`, within the `|V_ph|^2 = 9` bound
(`signature_closure_3_phases`).

**T1.2 (finite-universe stabilization; proved).** Let `U` be finite with
`|U| = n`, and `Phi: 2^U -> 2^U` monotone and extensive.  Then for every
`P_0 subset U`:
1. `P_0 subset P_1 subset ...` is monotone and each strict step adds at least
   one species, so at most `n - |P_0|` strict steps occur;
2. `P_k = P_{k+1}` for some `k <= n - |P_0|`, and `P_k = cl(P_0)`, the least
   fixed point of `Phi` containing `P_0`;
3. `cl` is extensive, monotone and idempotent;
4. the bound is attained: the chain grammar `(s_i, s_i) -> s_{i+1}` on
   `U = {s_0,...,s_{n-1}}` from `P_0 = {s_0}` has orbit lengths
   `1,2,...,n` and `n-1 = n - |P_0|` strict rounds;
5. if `Phi` is monotone but not extensive, raw iteration can 2-cycle: on
   `U = {a,b}`, the map `empty -> empty, {a} -> {b}, {b} -> {a},
   {a,b} -> {a,b}` is monotone, not extensive, and cycles `{a} <-> {b}`.

*Proof.* (1)–(3) are the standard finite-knaster–tarski argument; (4) direct
induction; (5) explicit witness `core.non_extensive_cycle_witness`.  This is why
the cumulative union in the Round-13 brief (`P_n union ...`) matters.

Exact exhaustive evidence in `data/results.json["finite_closure"]`:

| check | enumeration | result |
|---|---|---|
| all set maps on `n=2` | 256 maps | 9 monotone extensive, 36 orbit checks, 0 failures; 1 monotone non-extensive cycle witness |
| all extensive maps on `n=3` filtered monotone | 4096 extensive maps → 216 monotone extensive | 1,728 orbit checks, 0 failures |
| all total single-valued grammars on `n=3` | `3^9 = 19,683` grammars × 8 starts = 157,464 orbits | 0 failures; max rounds by `|P_0|`: size 1→2, 2→1, 3→0 |
| chain tightness | `n=4` and `n=8` | rounds `3 = 4-1` and `7 = 8-1`, tight |
| seeded sample `n=4` (support only) | 2,000 grammars, seed 1304, 32,000 orbits | max rounds 3, 0 failures |

The `n=4` sample is supporting evidence only; the theorem is proved for all
finite `n`.

## 4. Hierarchy and growth obstruction

**T2.1 (bounded-complexity hierarchy obstruction; proved).** Fix a declared
complexity `mu: V -> Z>=0` and bound `B`.  Suppose every species reachable from
`P_0` lies in `U_B = {x : mu(x) <= B}` and `|U_B| = n_B < infinity`.  Define a
*strict hierarchy step* as a round adding at least one species whose `mu`
exceeds the maximum `mu` of all previous species.  Then every strict hierarchy
has at most `B - max mu(P_0) <= B` strict steps (equivalently at most `B+1`
distinct strictly increasing rank levels), and the total number of rounds
with any new species is at most `n_B - |P_0|` by T1.2.  *Proof:* each strict
step strictly increases an integer bounded above by `B`; total rounds bounded
by T1.2.  Exact checks: all strictly increasing rank sequences in `{0..B}` for
`B=1..4` (longest trace has `B` strict steps), and a rank chain grammar with
`mu(r_i)=i`, `(r_i,r_i)->r_{i+1}` attains exactly `B` strict steps for every
`B <= 4` (`hierarchy.rank_chain_bound`).  Corollary: an unboundedly growing
hierarchy cannot exist in a finite universe.

**T2.2 (finite schema, unbounded species hierarchy; proved).** On the
single-letter word alphabet with elementary species `{"1"}` and the finite
concatenation schema `(x,y) -> xy`, induction gives
`P_n = {1^k : 1 <= k <= 2^n}`.  Hence `|P_n| = 2^n` and `max_width(P_n) = 2^n`
grow without bound, every round adds new species (`2^{n-1}` of them for
`n>=1`), and no finite round stabilizes.  The *grammar size* is constant (1
elementary species + 1 schema).  Two consequences:

1. **A bounded width cap is not a certificate.** Truncating the same schema to
   width `<= 2` gives the orbit `{1} -> {1,11} -> {1,11}`; the truncated system
   is at a truncated fixed point while the untruncated next round adds `111`
   and `1111` (`hierarchy.truncated_doubling_fixed_point`).
2. **Bounded scans never prove global closure** for a growing schema.  What
   *can* certify closure is a **fixed point of the untruncated operator**:
   T3.3.

Exact finite evidence: rounds `0..6` have species counts `1,2,4,8,16,32,64`
and max widths `1,2,4,8,16,32,64` matching `2^n` exactly; number of words of
width `<= W` over an alphabet of size 2 is `sum_{k=1..W} 2^k` (`2,6,30,510,131070`
for `W=1,2,4,8,16`), so every width cap defines a finite universe.

**T2.3 (finite-congruence quotient collapse; proved).** Let `~` be an
equivalence relation on `V` with `m` classes, and suppose `Phi_G` respects it:
`a ~ a'`, `b ~ b'` and `(a,b) -> m` imply some rule `(a',b') -> m'` whose
outcome species are elementwise equivalent to those of `m`.  Then the induced
class-level operator is well-defined, extensive and monotone, so by T1.2 the
class-level closure stabilizes in at most `m - |[P_0]|` strict rounds.  Hence
unbounded hierarchy is impossible after quotienting by any finite congruence.
*Tightness:* the class chain grammar attains `m-1` rounds for `m = 2,4,8,14`
(`quotient_chain_witness`).  *Addition instance:* the charge quotient
`Z_m` with elementary `{1}` closes under addition in `4` rounds for `m=14`
(`1,2,4,8,14` classes by round), inside the `m-1 = 13` bound
(`quotient_addition_closure`).
*Necessity of congruence:* reversal equivalence on words is not a congruence:
`x = 01 ~ 10 = x'`, `y = 1`, yet `x.y = 011`, `x'.y = 101`, and
`reverse(011) = 110 != 101`; the quotient operator is not well-defined
(`reversal_congruence_failure`).  Therefore an observed "unbounded species
hierarchy" in a finite charge/phase quotient signals either non-congruence
(product does not respect the equivalence) or a vocabulary not actually
quotiented (word/molecule identity retained).

**T2.4 (finitary compactness vs non-finitary limits; proved).**
1. *Finitary case:* if `x in Phi(P)` implies `x in Phi(P')` for some finite
   `P' subset P` (automatic for binary reaction grammars), then
   `cl(P_0) = union_n P_n` is a fixed point: extensivity gives `P_0 subset W`
   for `W = union_n P_n`; if `x in Phi(W)`, then `x` lies in `Phi(P')` for a
   finite `P' subset W`, and since `P'` is contained in some finite stage
   `P_n`, `x in Phi(P_n) = P_{n+1} subset W`.  Hence `Phi(W) subset W`, so
   `W = cl(P_0)`.  In particular every species enters at a finite stage while
   the *stage* needed for width `k` need not be uniformly bounded in `k` (T2.2:
   width `2^n` enters at round `n`).
2. *Non-finitary case:* the omega-step union need not be a fixed point.
   Explicit exact counterexample on `N U {omega}`: `Phi(S) = S U {max(S)+1}`
   for finite `S` (and `Phi(N) = N U {omega}`).  Finite stages are
   `P_n = {0,...,n}`; the finite union of stages `{0,...,limit}` maps to
   `{0,...,limit+1}` (strictly larger), and the infinite union `N` maps to
   `N U {omega}`; the least fixed point above `{0}` is `N U {omega}` and is not
   reached by omega-step iteration alone.  Verified at `limit = 4` in code.
   This is exactly why the finitary property of pairwise reaction grammars is
   stated rather than assumed for arbitrary operators.

## 5. Bounded generating grammar versus unbounded species/molecules

**T3.1 (finite ground reaction table ⇒ finite closure; proved).** If all
reactants and products of the finite grammar `G` lie in a finite occurring set
`U_G`, then `cl_G(P_0) subset U_G union P_0`; it is finite and by T1.2
stabilizes in at most `|U_G union P_0| - |P_0|` rounds.  Finite instance:
`G = {(a,b)->c, (c,a)->c, (a,a)->b}` from `{a,b}` stabilizes in 1 round at
`{a,b,c}` (`ground_table_finiteness_example`, bound 1 attained).

**T3.2 (concatenation generator criterion; proved).** Let `E` be a finite set
of words over a finite alphabet and close under concatenation.  Then `E^+` is
finite iff `E subset {epsilon}`.  *Proof:* if some `u in E` has `|u| >= 1`,
then `u^1, u^2, ...` have strictly increasing lengths and are distinct,
infinitely many species; if `E subset {epsilon}` the closure is `{epsilon}` or
empty.  Exhaustively verified over all 64 generator sets of nonempty words of
width `<= 2` over `{a,b}` with closure cap width 10: 0 mismatches; the direct
witness `u^2` of width `<= 4` always appears (`concat_criterion_exhaustive_check`).

**T3.3 (CNF pumping criterion and fixed-point detection; proved).**
(a) For a CNF grammar (no epsilon, no unit rules), the word language is
infinite iff some productive nonterminal `A` reachable from `start` lies on a
directed cycle of the *growth graph* whose edges `A -> B, A -> C` come from
rules `A -> B C` with both `B, C` productive.  *Proof sketch:* such a cycle
gives `A =>+ u A v` with `|uv| >= 1` because each sibling is productive and
contributes at least one terminal; pumping yields infinitely many distinct word
lengths.  Conversely a finite language has derivation trees with no repeated
productive nonterminal on any root-to-leaf path, so no such cycle exists.
Implemented exactly in `grammar.language_is_infinite`; verified exhaustively on
all 1,024 two-nonterminal CNF grammars (4 terminal-rule subsets × 256
binary-rule subsets) against bounded derivations at caps 8, 12, 14: 550
infinite, 474 finite, 0 mismatch (`cnf_exhaustive_decision_check`), plus 7
named examples.
(b) *Fixed-point detection:* for the deterministic orbit of any grammar on any
universe, `P_n == P_{n+1}` implies `P_n` is a fixed point and hence
`P_n = cl(P_0)`.  So a finite scan that reaches a fixed point *is* a global
closure certificate; a truncated-cap fixed point is not (T2.2).

Grammar size vs species count, exact data: ground table example grammar size 3
rules → 3 species, 1 round; right-projection schema `xy -> y`, size 1 → 1
species, 0 rounds; doubling schema size 2 → `2^n` species at round `n`; CNF
grammar `S -> SS | a` has size 2 rules → infinite language.

## 6. Decomposability and "made of smaller things"

**T4.1 (decomposability criterion and failures of naive tests; proved).**
(a) *Decidability:* given a finite grammar and `mu`, whether `x` is composite
is decided by inspecting rules emitting `x` for reactants with strictly smaller
`mu` (`decompositions_of`).
(b) *Non-uniqueness:* `a,b,c,d` irreducible of `mu=1`, `x` of `mu=2`, rules
`(a,b)->x` and `(c,d)->x`: `x` has two distinct irreducible decompositions
(`nonunique_factorization_example`).
(c) *Cost is not determined by parts:* with `mu = word length`, the three
rules `(01,10)->010` (`3 < 4`, subadditive), `(01,10)->010110` (`6 > 4`,
superadditive) and `(01,10)->0110` (`4 = 4`, additive) show that no universal
additivity/subadditivity/superadditivity law holds for a general declared
product grammar (`cost_nonadditivity_examples`).
(d) *Round-11 commitment audit:* of the 8 committed
`decomposable_species_removed` records, 2/4 Rule-184 alternating records have
component widths `[1,3]` for a composite of width `3` — a component is *not
strictly smaller* than the composite — so the committed removal filter is a
weak support-decomposition test, not the strict `mu(part) < mu(composite)`
criterion.  All 8 records satisfy offset+width fit; strict fraction by rule:
Rule 110 `0` records, Rule 54 `2/2`, Rule 184 alternating `2/4`, Rule 184 zero
`2/2` (`round11_decomposition_record_audit`).

**T4.2 (dynamical decomposition, linearity and interaction; proved within
caps).** Exhaustive GF(2)-linearity `F(x XOR y) = F(x) XOR F(y)` on the
`N=5` ring (1,024 pairs per rule):

| rule | linear | union-decomposable words (width ≤ 4, T=2) | free splits | interacting splits |
|---|---|---|---|---|
| 90 | yes | 13 (3 all-interacting) | 26 | 38 |
| 102 | yes | 1 (15 all-interacting) | 2 | 62 |
| 170 | yes | 16 (0 all-interacting) | 64 | 0 |
| 54 | no | 0 (16 all-interacting) | 0 | 64 |
| 110 | no | 1 (15 all-interacting) | 2 | 62 |
| 184 | no | 5 (11 all-interacting) | 10 | 54 |

(Rules 90, 102, 170 are GF(2)-linear; the "interacting" union splits for Rule
90 are XOR-overlap cancellations where `F(a) | F(b)` differs from
`F(a) XOR F(b)`, not nonlinear forces — linear superposition must be stated in
the XOR form of D2.7.  For nonlinear rules 54/110/184 the divergence is genuine
interaction: e.g. Rule 110 on `11` splits into `{1},{1}` whose union evolution
diverges at step 2; Rule 54 on `11` diverges at step 1; Rule 184 on `11`
diverges at step 1.)  Consequently "support-decomposable" does not imply
"dynamically free": decomposability/irreducibility is a joint property of the
declared product grammar, the declared size measure `mu`, the declared horizon
and the declared gauge, and cannot be read off from an instantaneous picture or
a single cost equality.

## 7. Breakdown of particle description and self-constructing/reproducing objects

**T5.1 (closure obstruction from an observed interaction table; proved).**
Let `P` be a finite declared species set and let a finite set of observed pair
interactions be given.  (i) If any declared pair with both reactants in `P`
emits a species outside `P`, then `P` is not product-closed and any closed set
containing `P` contains that species.  (ii) If any endpoint-composable pair in
`P` has no declared outcome, totality fails and the closure cannot be
certified from the table.  (iii) The closure of a finite *partial* ground table
is well-defined and finite (T3.1) but may be a partial fixed point that is not
total.  *Proof:* immediate from T1.1 and T3.1; exact witness records in
`core.check_closed`.

**T5.2 (mass/multiplicity obstructions and resource constructions; proved).**
Let a finite multiset rewrite chemistry have an additive mass `m: species ->
Z>=0` and suppose every rule is mass-balanced (`sum_in m = sum_out m`).
(i) From initial multiset `{X}` with `m(X) >= 1`, no reachable multiset can
contain two copies of `X`, since every reachable multiset has total mass
`m(X) < 2 m(X)`.  (ii) If every rule is *multiplicity-nonincreasing*
(`|out| <= |in|`), then total multiset size can never increase from 1 to
`>= 2`.  (iii) Both obstructions are sharp: with a resource species `E` and
balanced rule `(X, E) -> (X, X)` (mass 2 = 2), two copies of `X` are reached
from `{X,E}` in one step.  (iv) Under a positive mass invariant, the reachable
multiset state space at mass bound `M` is finite (counted by the generating
function of masses; `M=4`, masses `1,1,2` gives 22 multisets, formula matches),
so reachability is an exact finite-state BFS.  Exact checks: all 8,192
subsets/networks of the 13 mass-balanced rules on `{X,R}` (`m=1,1`) from `{X}`
never reach two copies of `X`; all 14 resource networks containing
`(X,R)->(X,X)` reach two copies from `{X,R}`; all 191 multiplicity-nonincreasing
networks (up to 2 rules) from `{X}` never exceed size 1.

**T5.3 (exact ECA one-step duplication classification; proved).** On the
zero-padded line of width 9 with a single 1 at cell 4, an ECA rule produces
exactly the two separated 1s at cells 3 and 5 in one step iff
`f_R(0,0,0) = 0`, `f_R(0,0,1) = 1`, `f_R(1,0,0) = 1`, `f_R(0,1,0) = 0`
(neighbourhoods 011, 110, 111 unconstrained on this input), so exactly
`2^4 = 16` rules do so:
`{18,26,50,58,82,90,114,122,146,154,178,186,210,218,242,250}`.  Rule 90 is
one of them: `000010000 -> 000101000` (two copies of the object `1` at
distance 2 > radius 1), and at `t=2` gives `001000100` (two copies at distance
4), with one-count `1,2,2,4`.  This is an explicit finite construction of
self-duplication inside ECA, and its mass (number of 1s) is *not* conserved —
consistent with T5.2's obstruction requiring a resource or non-conservation.
Nested self-construction in chemistry: with masses `A=1, R=2, Z=2` (declared
composite `Z = A + B` containing `A`), the balanced rule `(A,R)->(A,Z)` emits a
copy of `A` plus a composite containing `A`; from `{A}` alone the rule cannot
fire (`self_constructing_nested_example`).

## 8. Connection to the Round-11 closure blockers

The committed Round-11 tables are parsed as data and re-analysed by the
criteria above (`data/results.json["rule11_bridge"]`).  Exact numbers:

**Rule 110** (544 collision entries, 7 table species
`{S01,S03,S04,S05,S06,S07,S08}`, 8 discovered `S01..S08`, 3 emergent
`N01..N03`):

- outcome counts recomputed from entries and matching the committed summary:
  96 annihilation, 238 emergent-resolved, 210 unresolved;
- the 544 entries cover 14 catalogued species pairs (ordered): 9 resolved
  pairs and 5 unresolved pairs; the partial reaction grammar extracted from the
  334 resolved entries has these 9 declared species pairs (ordered):
  `(S03,S01)->N01`, `(S04,S01)->N02`,
  `(S05,S04)->N03`, `(S06,S04)->N03`, `(S07,S04)->N03`,
  `(S05,S01)->()`, `(S06,S01)->()`, `(S07,S01)->()`, `(S08,S01)->()`;
- **closure step:** `P_0` is not closed under resolved rules (5 `product_outside`
  violations); the partial closure is `P_1 = P_0 U {N01,N02,N03}` (10 species)
  reached in 1 round and it *is* a partial fixed point (no declared rule has a
  reactant in `{N01,N02,N03}`), hence by T3.3/T3.1 it is the exact partial
  closure of the committed table;
- **totality failure:** 5 of the 14 catalogued pairs — `(S05,S03)`, `(S06,S03)`,
  `(S07,S03)`, `(S08,S03)`, `(S08,S04)`, 42 entries each, total 210 — have no
  declared outcome (`unresolved`), and 91 of the 100 ordered pairs on `P_1` are
  undeclared.  So the table is not total-closed in the sense of T1.1, and the
  210 unresolved entries are exactly the totality obstruction, not a finite
  closure;
- **residual growth (bounded evidence only):** unresolved residuals have
  `span_at_T` between 29 and 111 (median 80), all strictly greater than the
  maximum `P_0` width 27; per pair: `(S05,S03)` 53–103 vs input width sum 21,
  `(S06,S03)` 52–92 vs 26, `(S07,S03)` 76–97 vs 26, `(S08,S03)` 29–58 vs 30,
  `(S08,S04)` 87–111 vs 30.  This is exact finite-table evidence of growing
  complex residuals; it is **not** a proof of an unbounded hierarchy (the pair
  products involving the residuals are undeclared);
- **one-step width growth (bounded evidence only):** among the 3 new species,
  widths are `N01=38`, `N02=37`, `N03=20`; `2/3` exceed the maximum `P_0` width
  27.  By T2.1 this is a one-step strict rank step; no further conclusion is
  drawn because the next products are undeclared;
- **non-pairwise exception:** of 5 committed composition experiments, 4 are
  testable with the count-only charges (12/12 exact checks) and 1
  (`unresolved_pair_plus_third`, reactants `S05,S03,S01`) emits an unregistered
  species `EMERGENT(q=7,e=0,w=46)`, which lies outside the 10-species partial
  closure `P_1` (`N03` has `q=7, e=0, defect_width=20 != 46`).  Under T5.1(iii)
  the observed 3-body interaction adds at least one further species, so the
  committed catalogue is not closed even under the partial interpretation;
- **table-relative charges:** the committed count-only linear system has 10
  variables (species order `N01,N02,N03,S01,S03..S08`), rank 7, nullity 3,
  1,059 verification checks, with 210 unresolved entries excluded; the
  count+velocity system has rank 10, nullity 0.  By T5.1 the charge equations
  are constraints only on *declared* products; on undeclared pairs there is no
  constraint, which is the formal reason the charges are table-relative.

**Rule 54** (10 entries, 3 species `S01,S02,S03`): 2 annihilation, 8
emergent-resolved; 3/3 declared pairs have outcomes (0 undeclared pairs);
`P_0` is not closed (2 `product_outside` violations), partial closure adds
`R54-N01` at round 1 (`P_1` size 4) and is a partial fixed point; 13 of 16
ordered pairs on `P_1` are undeclared.

**Rule 184 alternating** (2 entries, 2 species): both declared collisions are
annihilation (empty outcome multiset), so `P_0 = {R184-S01, R184-S02}` is
closed at round 0 under resolved rules.  Rule 184 zero background has 1 species
and no collision entries (1 negative control, adjacent-cluster witness
`horizon=12, ring=61, moving_right_with_gap1=true`).  Closure-theoretically,
annihilation-only tables are the trivially closed case; totality beyond the
simulated pairs is still not established.

## 9. Counterexample ledger (naive conjectures refuted)

| naive conjecture | verdict | exact witness |
|---|---|---|
| monotone iteration without cumulative union always stabilizes | refuted | `Phi`: `{a} <-> {b}` on `{a,b}` (`core.non_extensive_cycle_witness`) |
| finite grammar ⇒ finitely many species | refuted | concatenation schema: `2^n` species at round `n` (`hierarchy.concat_word_schema_rounds`) |
| unbounded species ⇒ unbounded grammar | refuted | 2-item doubling schema generates widths `2^n` |
| bounded width cap fixed point ⇒ globally closed | refuted | width-2 truncation `{1,11}` fixed while `111,1111` appear (`hierarchy.truncated_doubling_fixed_point`) |
| quotient by an equivalence stabilizes regardless of compatibility | refuted | reversal equivalence is not a congruence (`hierarchy.reversal_congruence_failure`) |
| finitary closure property holds for arbitrary set operators | refuted | non-finitary `Phi(N) = N U {omega}` (`hierarchy.non_finitary_iteration_counterexample`) |
| decomposability into smaller parts is unique | refuted | `(a,b)->x`, `(c,d)->x` (`decomposability.nonunique_factorization_example`) |
| product cost equals sum of part costs | refuted | word rules with lengths 3/6/4 vs 4 (`cost_nonadditivity_examples`) |
| Round-11 removed composites are all strict decompositions into smaller parts | refuted | 2/4 Rule-184 alternating records have component width 3 = composite width 3 (`round11_decomposition_record_audit`) |
| support-decomposable ⇒ dynamically non-interacting | refuted | Rules 54/110/184 interacting splits; Rule 90 XOR-overlap splits (`line_union_dynamics`) |
| a mass-conserved chemistry self-reproduces from a single copy | refuted | exhaustion over all 8,192 mass-balanced `{X,R}` networks from `{X}` (`mass_obstruction_exhaustive_check`) |
| a multiplicity-nonincreasing chemistry can increase total count | refuted | exhaustion over 191 networks (`multiplicity_nonincreasing_obstruction_check`) |
| the Round-11 Rule-110 table species set is closed | refuted | 5 `product_outside` violations, partial closure adds `N01,N02,N03`; 210 undeclared entries (`rule11_bridge`) |
| pairwise closure suffices for the committed Rule-110 3-body experiment | refuted | unregistered `EMERGENT(q=7,e=0,w=46)` outside `P_1` |

## 10. Limitations, open problems, next step

- **Bounded checks only inside declared caps.** Exhaustive `n=3` map/grammar
  checks, the all-256-ECA duplication scan, width-`<=4` decomposition dynamics
  and the bounded chemistry BFS are exact for those caps; no asymptotic claim
  is drawn from them.  The general statements (T1.1, T1.2, T2.1–T2.4, T3.1–T3.3,
  T4.1, T5.1–T5.3) are proved analytically.
- **No closure claim beyond the Round-11 table caps.** The Rule-110 partial
  closure (10 species) is exact *for the committed table under the partial
  interpretation*.  It is not total: 5 declared pairs / 210 entries unresolved
  and 91/100 ordered pairs on `P_1` undeclared; residuals are not assigned
  species.  Whether the unresolved residuals are composites of known species,
  glider guns or a genuinely new species family is open (connect to the
  Stage-B closure-chemistry and domain-simulator lanes).
- **Non-pairwise composition.** The single unregistered `w=46` 3-body product
  shows pairwise closure is incomplete; a general multi-body rewrite grammar
  is not constructed here (no overclaim of an associative or total interaction
  algebra).
- **General word-rewriting closure decidability.** T3.2/T3.3 cover the
  declared concatenation and CNF classes; closure decidability for arbitrary
  finite string-rewriting schemas is undecidable in general and is *not*
  claimed or reproved here.
- **ECA reproduction.** T5.3 is a one-step single-cell classification on the
  zero-padded line; it is not a general reproduction theory for composite
  objects, and no claim about Rule 110 self-reproduction is made.
- **Next step.** Feed T1.1/T5.1 and the exact Rule-110/Rule-54 closure
  certificates to `closure-chemistry` (A3) and the Stage-B `domain-simulator` /
  `cybernetics-chemistry` lanes: measure closure status under (i) partial
  interpretation, (ii) totality with unresolved pairs left open, and (iii)
  multi-body interactions; treat the 210 unresolved entries and the `w=46`
  exception as explicit exclusions rather than assigning outcomes.
