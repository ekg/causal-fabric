# Round-19 lane `round19_distinctions` — interface distinctions, minimal sufficient quotients and non-canonicity

Owner: `round19-distinctions`; claim prefix `R19DIST-`; round 19.
Owned paths: `experiments/round19_distinctions/**` and
`tests/test_round19_distinctions.py` only.  Sibling files and root documents
are read only as committed text/JSON/TSV; nothing is imported from siblings.

## 0. Short verdict

* **Definitions (deliverable 1).**  Precise definitions are given for an
  arbitrary finite spacetime interface/region `A`: boundary input set `X`,
  admissible continuation set `E`, behavior `F_A: X x E -> Y_e`, induced
  equivalence `x ~_A x' iff for all e in E, F_A(x,e)=F_A(x',e)`, and quotient
  `D_E(A)=X/~_A`, with distributed tuple observations, multiple outputs,
  interventions, composed/adaptive continuations and the bridge to the
  `ROUND19_BRIEF.md` finite-network model and organization gap.
* **Theorems (deliverable 2).**  The universal property is exact: a message
  `m` is sufficient iff `ker(m) subset ~_A`; the coarsest sufficient quotient
  is `D_E(A)`, unique up to unique bijection; every sufficient message `m`
  admits a unique factorization `q_A = phi o m` (so `D_E` is a quotient of
  `m`'s image).  The exact direction is recorded explicitly: the phrase
  "m factors through D_E" would mean `m = psi o q_A`, which is false in
  general and is refuted as N1.  Failure/non-canonicity cases are proved and
  exactly witnessed under non-closed continuation classes, restricted local
  operations, finite capacities, multiple interfaces, interventions and
  topology obstructions.
* **Certificates (deliverable 3).**  Bounded exact enumerations (caps below)
  recover prior Round-18 automata/transducer counts, certify communication
  complexity depth/leaf/rectangle-partition/rank/fooling data, connect
  partitions to the graphic matroid `M(K_n)` flat lattice, and exhibit an
  exact organization gap of 2 classes (1 exact bit) with cap-2 infeasibility.
* **Tests (deliverable 4).**  Green; manifest SHA-256 hashes verified;
  claims ledger `R19DIST-01..13`; result checks 18/18 passed.

## 1. Definitions (deliverable 1)

Let `X` be a finite nonempty set of boundary inputs of an interface/region
`A`.  A **continuation model** is a set `E` of admissible experiments and,
for each `e in E`, a finite output set `Y_e` and deterministic map
`F_{A,e}: X -> Y_e`.  The joint behavior is
`F_A(x,e) = F_{A,e}(x)` (equivalently a family of output maps
`(F_{A,j})_{j in J}` combined as the tuple `F_A(x,e) = (F_{A,j}(x,e))_j`).

* **Induced equivalence.**  `x ~_A x'` iff `for all e in E: F_A(x,e)=F_A(x',e)`.
* **Quotient.**  `D_E(A) = X / ~_A`, canonical map `q_A(x) = [x]`.
* **Sufficient message.**  `m: X -> M` such that `m(x)=m(x')` implies
  `F_A(x,e)=F_A(x',e)` for every `e in E`; equivalently
  `ker(m) subset ~_A` (as relations on `X`).
* **Distributed observations.**  A continuation may return any finite tuple of
  local observations; a tuple-valued observation is one experiment, so
  `~_A` is the intersection of the per-port equivalences.
* **Multiple outputs.**  Outputs `F_{A,1},...,F_{A,k}` combine pointwise;
  `~_A = meet_j ~_{F_j}` in partition refinement order.
* **Interventions.**  In a declared finite deterministic structural model, an
  intervention `do(V=v)` is a further experiment `F_{A,do(V=v)}`.  The
  interventional family `E_int` contains the observational family `E_obs` and
  can strictly refine `~` (see §5.4).
* **Composed/adaptive continuations.**  `e;e'` composes continuations by
  feeding observations forward; an adaptive continuation is a finite rooted
  decision tree with internal nodes labelled by experiments and branches
  indexed by observed outcomes.  `cl(E0)` is the closure of `E0` under
  stopping and finite adaptive composition (T3).
* **Local network interface (bridge to `ROUND19_BRIEF.md`).**  For a fixed
  finite DAG `G` with boundary inputs `X`, declared boundary-input partitions
  `I_j`, edge maps `m_e: X -> A_e`, local deterministic vertices and output
  maps `F_j`: source constraints `ker(I_j) subset ker(m_e)` (single input:
  arbitrary functions of `X`), vertex constraints
  `meet_{i in In(v)} ker(m_i) subset ker(m_e)`, output constraints
  `meet_{i in In(o)} ker(m_i) subset ker(F_j)`, capacities
  `|image(m_e)| <= cap_e`.  Any cut `c` separating boundary inputs from an
  output used by `e` satisfies `meet_{e' in c} ker(m_{e'}) subset ~_A` (T7).
  The organization gap uses cost `sum_edges log2 |image(m_e)|` (exact integer
  bits when alphabets are powers of two) or integer edge class counts, with
  the declared local relaxation (decouple shared edges and take the maximum of
  independently optimized per-output minima).

## 2. Main theorems (deliverable 2)

* **T1 (existence, uniqueness, universal property).**  `~_A` is an
  equivalence relation; `D_E(A)` exists for any finite `X` and any `E`,
  unique up to unique bijection.  `m` is sufficient iff `ker(m) subset ~_A`.
  Every sufficient `m` has a unique `phi: image(m) -> D_E(A)` with
  `q_A = phi o m`, and `D_E(A)` is the coarsest sufficient quotient.  The
  sufficient partitions form the principal ideal
  `{pi : pi refines ~_A}` of size `prod_{B in ~_A} Bell(|B|)`.
  *Direction note.*  `q_A = phi o m` (equivalently `ker(m) subset ~_A`) is
  the correct statement.  `m = psi o q_A` would require `~_A subset ker(m)`
  and is false for `m = identity` whenever `~_A` is nontrivial (refuted N1).
  *Exhaustive check:* all 15 partitions of a 4-point set, 4 experiment
  families; all sufficient partitions factor through `~_A` via `m`, no
  non-sufficient partition does; ideal sizes match `prod Bell`.
* **T2 (finite separating subfamily).**  For finite `X` and arbitrary `E`
  there is `E0 subset E` with `|E0| <= C(|X|,2)` and `~_{E0}=~_E`.
  *Exact check:* `X={0,1,2,3}`, all 16 binary experiments: no single
  experiment separates all 4 points; a 2-experiment witness exists
  (indices 3 and 5), so the exact minimum is 2 (exhaustive through size 3).
  *Finiteness essential:* for `X = N` with `E_n` testing the first `n`
  points, `~_E` is equality but no finite subfamily separates all pairs.
* **T3 (adaptive closure does not refine).**  `~_{cl(E0)} = ~_{E0}`; hence
  `D_E` and the minimal message class count are unchanged by adaptive
  composition.  *Exact check:* two families on 4 points, decision trees up to
  depth 2 (tree counts 1, 3, 27 for 2 experiments); partitions at depths 1
  and 2 equal the base partition.  (Refuted naive strictness claim N7.)
* **T4 (automata minimization and closure).**  For a reachable `n`-state DFA,
  words of length `<= n-1` determine the Myhill-Nerode partition, equal to
  Moore refinement.  *Exact census:* all binary DFAs with start 0: `n=2`, 64
  automata, 0 failures, minimal-state distribution `{1:40, 2:24}`; `n=3`,
  5832 automata, 0 failures, distribution `{1:2376, 2:1400, 3:2056}` (words
  up to `2n` add no splits).  If `E0` is closed under continuation
  composition then `~_{E0}` is a right congruence and the quotient carries
  the induced transition structure; if not closed, congruence can fail: the
  3-state DFA `accept={0,2}`, `a: 0->0,1->2,2->2`, `b: 0->2,1->0,2->1` with
  `E0={a,b}` has 2 blocks (`0~1`, `2` separate) vs 3 in the closure adding
  `ab`, and `0~_{E0}1` while `delta(0,a)=0` and `delta(1,a)=2` are not
  `~_{E0}`-equivalent.
* **T5 (communication matrix = row quotient).**  In the one-way model
  `X=X_A x X_B`, `E={e_y}`, `F((x_A,x_B),e_y)=f(x_A,y)`, `D_E` is the row
  quotient (`|D_E|` = number of distinct rows).  For two-way deterministic
  protocols with transcript-determined output: leaves are monochromatic
  rectangles, so `P_rect <= L <= 2^D`, `ceil(log2 rank_Q(M)) <= D`, and
  `ceil(log2 |fooling|) <= D`.
* **T6 (partition lattice = flats of `M(K_n)`).**  For `|X|=n`, the
  refinement lattice of partitions of `X` is isomorphic to the flat lattice
  of the graphic matroid of `K_n` on `C(n,2)` atoms (pair distinctions), with
  rank `n - #blocks`; verified exhaustively for `n=3,4,5` (5, 15, 52 flats
  equal Bell numbers; `n=4` f-vector `(1,6,7,1)` with 4 triangle type `3+1`
  and 3 pair type `2+2` rank-2 flats).
* **T7 (cut necessity and organization gap).**  Every cut message partition
  refines `~_A`.  For a single shared edge feeding two binary outputs on a
  4-point `X` (`F1` = first bit, `F2` = second bit): global minimum is 4
  classes = 2 exact bits (joint target = identity); decoupled local maximum is
  2 classes = 1 bit; exact gap `Delta = 2 classes = 1 bit`; cap enumeration:
  0 realizations for cap 1, 2, 3 and exactly 1 (identity) for cap 4.
* **T8 (failure modes / non-canonicity).**  See §5.
* **T9 (non-submodularity).**  Integer class count `#blocks` fails
  submodularity at `n=4` (6 ordered violations; witness `p=(0,0,0,1,1)`,
  `q=(0,0,1,0,1)`: meet 4, join 1, `4+1 > 2+2`); the log-cardinality
  inequality `blocks(meet)*blocks(join) <= blocks(p)*blocks(q)` fails at
  `n=5` (30 violations; witness `p=(0,0,1,1,2)`, `q=(0,1,0,1,2)`:
  `5*2 > 3*3`).  Hence quotient cardinality is not a matroid/polymatroid
  submodular capacity even though the refinement lattice is geometric (T6).

## 3. Recovered prior results (Round 18, read as committed text)

Convention matched to committed `R18CACH-04`/`R18CAAU-05`/`R18CSPA-06`:
binary local rule on window `[0,W]`, first offset MSB in the truth table,
delay `d0=max(0,b)`, state length `L=d-a`; independently reimplemented in
`core.py` (no sibling import).  All recovered rows match:

* all 256 fixed-window `[0,2]` rules: Mealy `q` distribution
  `{1:4, 2:12, 3:96, 4:144}`; `q=1` rules `tt in {0,85,170,255}`;
  independent suffix-profile `profile_q` equals Mealy `q` (0 failures);
* dependency-hull census `{1:8, 2:20, 3:88, 4:140}`, hull widths
  `{0:8, 1:20, 2:228}`;
* reduced nonlinear pair NOR3 `tt=1` has `q=3` vs `tt=6` `q=4` at identical
  dependency set `{0,1,2}`; fixed-window `tt=3` `q=3` vs `tt=60` `q=4`, while
  on hull `[0,1]` both have `q=2` (the committed audit caveat preserved);
* left-permutive rules: all 20 rules with `W<=2` have `q=2^W` (0 failures);
* AND-shift and OR-shift: `q=W+1` for `W<=6` (0 failures);
* threshold rules: `C(W,theta-2)+C(W,theta-1)+C(W,theta)` for `W<=6`, all
  `theta` (0 failures).

## 4. Communication complexity exact certificates

Exact 4x4 certificates (protocol depth `D`, min monochromatic leaves `L`,
min rectangle partition `P_rect`, max fooling set `F`, GF(2) rank, rational
rank):

| function | rows | cols | D | L | P_rect | F | GF(2) | Q-rank |
|---|---|---|---|---|---|---|---|---|
| EQ | 4 | 4 | 3 | 8 | 8 | 4 | 4 | 4 |
| NEQ | 4 | 4 | 3 | 8 | 8 | 4 | 4 | 4 |
| GT | 4 | 4 | 3 | 7 | 7 | 4 | 3 | 3 |
| GE | 4 | 4 | 3 | 7 | 7 | 4 | 4 | 4 |
| DISJ | 4 | 4 | 3 | 7 | 7 | 4 | 4 | 4 |
| INTER | 4 | 4 | 3 | 7 | 7 | 4 | 3 | 3 |
| XORpop | 2 | 2 | 2 | 4 | 4 | 2 | 2 | 2 |
| ANDpop | 4 | 4 | 3 | 7 | 7 | 3 | 2 | 3 |
| ORall | 4 | 4 | 3 | 7 | 7 | 4 | 4 | 4 |
| MAJ | 3 | 3 | 3 | 5 | 5 | 3 | 3 | 3 |
| SUMge3 | 4 | 4 | 3 | 7 | 7 | 4 | 4 | 4 |

`EQ_2` has exact depth 3 while fooling-set and rank bounds give only 2 bits
(refuted N8).  Exhaustive 3x3 census of all 512 Boolean functions: 0 strict
gaps `P_rect < L` and 0 strict gaps `ceil(log2 P_rect) < D`; the general gap
question is open (Q4), not claimed.

## 5. Failure and non-canonicity certificates (deliverable 3)

1. **Non-closed continuation classes (N2):** the 3-state DFA above; `E0`
   partition 2 blocks, closure partition 3 blocks, `E0` not a congruence.
2. **Restricted local operations (N3):** `X` 4 points, target `{01}|{23}`,
   allowed messages `f = {0}|{1}|{23}` and `g = {01}|{2}|{3}`; both are
   sufficient (2 sufficient allowed), neither is coarser than the other, and
   the global coarsest sufficient `{01}|{23}` is not allowed: no canonical
   least/coarsest allowed interface.
3. **Finite capacity / multiple interfaces (N4):** shared edge with two
   binary outputs; each local quotient has 2 classes `<= cap=2` but the joint
   quotient has 4 classes, so cap 2 admits 0 realizations; class gap 2, exact
   bit gap 1.  Joint size is not the max of local sizes.
4. **Local quotient interfaces not jointly realizable:** both parties see only
   `{01}|{23}` (`view_a = view_b`), target identity; allowed message set has
   2 elements per party (view or constant), 0 realizations at cap 4 despite
   each party's own local behavior being constant (1 class).
5. **Topology obstruction:** only the first-bit view reaches the decoder and
   `F` is the second-bit output; `ker(view) subset ker(F)` fails, 0
   realizations at any capacity.
6. **Interventions (N6):** 4 deterministic SCM models with fixed `f_Z(u)=u`
   (parameter `(a,b,c,d) = (f_Y(0,0), f_Y(0,1), f_Y(1,0), f_Y(1,1))`):
   observational partition (3 blocks), `do(Z=0)` (3 blocks), `do(Z=1)`
   (2 blocks) are pairwise incomparable; their joint is the identity (4
   blocks).  Concrete pair `(0,0,0,0)` vs `(0,1,0,0)` agrees observationally
   `(0,0)` but differs under `do(Z=0)`.
7. **Infinite `X`:** no finite separating subfamily need exist (symbolic
   `X=N` witness, T2).

## 6. Naive claims ledger

Refuted (9): N1 wrong-direction factorization; N2 always congruence;
N3 canonical coarsest allowed interface; N4 joint = max local; N5 integer/log
quotient-cardinality submodularity; N6 observational/interventional
coincidence and canonical common interface; N7 adaptive closure strict
refinement; N8 fooling/rank exactness; N10 quotient cardinality determined by
dependency width alone.  Open (1): N9 strict rectangle-partition vs
protocol-depth gap beyond 3x3.

## 7. Literature provenance and caveats

Startup `web_search` (4 queries) response id `my1izoa0u7dcjq`; `fetch_content`
(2 URLs) response id `my1izqx2yacb8x`.  Sources recorded in
`results.json:startup`:

* CMU Myhill-Nerode handout `https://www.cs.cmu.edu/~emc/flac09/nerode.pdf`
  and Chicago lecture 5
  `https://klasses.cs.uchicago.edu/archive/2015/winter/28000-1/Lec5.pdf`:
  right-context equivalence, right-congruence quotient, minimal DFA states.
* BU CS 591 lecture 2
  `https://cs-people.bu.edu/mbun/courses/591_F19/notes/lec2.pdf` and TIFR
  lecture 2
  `https://www.tcs.tifr.res.in/~prahladh/teaching/2011-12/comm/lectures/l02.pdf`:
  monochromatic rectangle leaves, fooling-set `D(f) >= ceil(log2 |S|)`.
* Wikipedia graphic matroid:
  `https://en.wikipedia.org/wiki/Graphic_matroid` (tertiary; identity
  independently verified exhaustively here for `n<=5`).
* Observational equivalence notes
  `https://users.soe.ucsc.edu/~abadi/Papers/obsequi.pdf`: context/observer
  vocabulary only.

Caveats: these are course/tertiary references used for standard vocabulary
and conventions; no novelty or priority claim is made.  The search summary
for distributed/interventional equivalence was generic and is not used as a
theorem source; all promoted statements are self-contained finite proofs or
exact certificates in this lane.  No theorem numbers are relied upon.

## 8. Open problems

Q1 canonical minimal interface under cost/operation restrictions; Q2
infinite-`X` compactness conditions; Q3 general nonlinear Myhill-Nerode
`q_min`; Q4 protocol-depth vs rectangle-partition gap beyond 3x3; Q5
adaptive/one-way capacity separations; Q6 general causal-cut
characterization; Q7 joint realizability of multiple local quotients at
arbitrary capacities.

## 9. Caps, exact arithmetic and residual risks

* Caps: partitions `n<=5`; network `|X|<=4`; DFA census `n<=3`; local-rule
  window `W<=6`; 256 fixed-window rules; 4x4 communication matrices and all
  512 3x3 functions; matroids `n<=4`; adaptive depth `<=2`; subset search
  `k<=3`; graphic flats `n<=5`.
* Arithmetic is exact `int`/`Fraction` only; AST tests ban floats, complex
  literals, `math`/`random`/`time`/`datetime`/`secrets`/`numpy`/`scipy`/
  `statistics`/`decimal`, and sibling imports in lane code.
* Residual risks: bounded enumerations certify finite statements only; all-n
  claims are the symbolic statements T1-T9 with declared hypotheses;
  recovered Round-18 values are an independent reimplementation and match on
  every declared row, but only within the declared conventions/caps; the
  communication 3x3 gap census is a negative bounded finding, not a theorem;
  severity/status labels are editorial.
