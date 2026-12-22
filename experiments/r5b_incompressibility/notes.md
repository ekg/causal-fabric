# Notes — Round 5B lane 9: incompressibility, hardness, and phase scans

All numbers below are exact finite integers/rationals from
`data/results.json` unless marked as a derived float (log2 display) or as an
external literature citation (not reproved here).  Labels used:
**proved**, **exact finite enumeration**, **externally cited (not reproved)**,
**conjectural**, **refuted**.  No asymptotic claim is inferred from these
small shapes; finite observations that look like patterns are labelled as
finite observations.

## 1. Model and conventions

- Local elementary rule (identical to `context.md` / `seed.py`):
  `f_r(l,c,h) = (r >> (4*l + 2*c + h)) & 1`.
- Shape `(w,h)`: periodic ring of `w` cells, evolved `h-1` synchronous
  radius-one steps.  An `h x w` spacetime matrix is flattened row-major to a
  binary string of length `N = w*h`: row 0 is the initial state (cell 0 .. w-1
  left to right), then rows 1 .. h-1.  Initial integer `x` has cell `i = bit i`.
- For fixed `(rule,w,h)`, the `2^w` diagrams over all initial states are
  distinct because row 0 is retained.  This is checked for every rule and every
  shape in `tests/test_r5b_incompressibility.py` and in the scan.
- Rule classes are integer-valued and exact from the unique ANF over GF(2):
  - `constant` (ANF degree 0): `{0,255}` count 2;
  - `single_variable` (nonconstant function of at most one of l,c,h):
    `{15,51,85,170,204,240}` count 6;
  - `affine_multi` (degree 1, not single-variable):
    `{60,90,102,105,150,153,165,195}` count 8;
  - `degree2`: count 112;
  - `degree3`: count 128.
  These are not Wolfram classes and are not claimed to be complete invariants.

## 2. Representation classes and cost units

1. **Minimum binary SLP (`min_slp_size`)**: number of nonterminal rules
   including the root; terminals `0,1` are free.  Each rule is `X_i -> a b`
   with `a,b` terminals or previous nonterminals; root is `X_g`.  This is the
   exact smallest grammar problem for a single string (NP-hard in general, see
   Section 9 external citation).  Computed exactly for each needed string by a
   0/1 ILP (`slp.py`); every returned grammar is expanded and checked equal to
   the input string; the solver's zero gap and dual bound above `opt-1`
   certify integer optimality.  For N<=9 the ILP is cross-checked against
   independent exhaustive grammar enumeration (Section 4).
2. **Deterministic RePair (`repl_pair_equiv_size`)**: symbols `0,1` terminals,
   new nonterminals created in order; repeatedly replace the most frequent
   adjacent ordered pair (ties: lexicographically smallest ordered symbol-id
   pair; non-overlapping left-to-right).  `equiv_size = rule_count +
   max(0, final_length - 1)` adds a right-comb of new binary rules so the
   result is a binary SLP directly comparable to `min_slp_size`; it is an
   **upper bound** on the minimum, not a minimum.  RePair is a deterministic
   grammar-inference heuristic, not a claim about an optimal compressor.
3. **Canonical dyadic block DAG (`dyadic_dag` internal nodes)**: fixed balanced
   recursive split of an `h x w` rectangle (split rows when `h>=w` and `h>1`,
   otherwise columns), leaves are terminal bit ids `0,1`, internal nodes keyed
   by `(h_block,w_block,left_id,right_id)` and hash-consed.  `internal_nodes`
   excludes the two terminal leaf ids; an unshared full binary split tree has
   exactly `N-1` internal nodes and `2N-1` total nodes.  This is an exact
   canonical DAG size for a declared decomposition, not an optimized DAG.
4. **Shared ROBDD of a ring transducer**: for a fixed `w`, the one-step global
   map `F_r : {0,1}^w -> {0,1}^w`; each of the `w` output bits is represented
   as a reduced ordered BDD with the fixed natural input order
   `x_0,x_1,...,x_{w-1}`, with nodes hash-consed across all outputs.  Terminals
   are ids `0,1`; size reported as internal decision nodes.  `dd_encoding_bits
   = internal*(max(1,ceil_log2 w)+2*ceil_log2(2+internal)) + w*ceil_log2(2+internal)`
   is one concrete injective fixed-width DAG encoding, and `explicit_table_bits
   = w*2^w` is the full transition table.  Variable-order optimization is not
   attempted (see Section 9).
5. **Concrete enumerative grammar bit code**: `enum_code_bits(g) =
   gamma_bits(g) + ceil_log2(((g+1)!)^2)` where Elias gamma encodes `g` and the
   grammar index distinguishes the `((g+1)!)^2` syntactically distinct g-rule
   SLPs.  This is a valid injective code for this grammar class, **not** a lower
   bound on all conceivable codes.

## 3. Proved finite counting and entropy lemmas

### Lemma 1 (syntactic SLP counting; proved)

For a binary SLP with exactly `g` nonterminal rules, rule `i` chooses an
ordered pair from `2` terminals plus `i-1` earlier nonterminals, i.e. `(i+1)^2`
choices.  Therefore the number of syntactically distinct (possibly unreduced,
unused-rule-allowing) g-rule SLPs is exactly

`T(g) = product_{i=1..g} (i+1)^2 = ((g+1)!)^2`,

and the number with at most `g` rules is `B(g) = sum_{k=1..g} T(k)` (for
strings of length `>= 2`).  Exact values (`bounds.grammar_bound_table`):

| g | T(g) | B(g) | enum_code_bits(g) | fixed_index_rule_bits(g) |
|---:|---:|---:|---:|---:|
| 1 | 4 | 4 | 3 | 2 |
| 2 | 36 | 40 | 9 | 6 |
| 3 | 576 | 616 | 13 | 10 |
| 4 | 14,400 | 15,016 | 19 | 16 |
| 5 | 518,400 | 533,416 | 24 | 22 |
| 6 | 25,401,600 | 25,935,016 | 30 | 28 |
| 7 | 1,625,702,400 | 1,651,637,416 | 36 | 34 |
| 8 | 131,681,894,400 | 133,333,531,816 | 44 | 42 |
| 9 | 13,168,189,440,000 | 13,301,522,971,816 | 51 | 50 |
| 10 | 1,593,350,922,240,000 | 1,606,652,445,211,816 | 58 | 58 |
| 11 | 229,442,532,802,560,000 | 231,049,185,247,771,816 | 65 | 66 |
| 12 | 38,775,788,043,632,640,000 | 39,006,837,228,880,411,816 | 73 | 74 |

### Corollary 1 (counting lower bound; proved)

Any set `D` of `M` distinct binary strings mapped injectively to syntactic
SLPs must use at least one grammar with `g >= G(M) := min{g: B(g) >= M}`.
At most `B(g)` distinct strings of any length (and hence of fixed length `N`)
have `min_slp_size <= g`.  Additionally a `g`-rule binary SLP has maximum
expansion length `2^g` (by induction: terminals length 1, each binary rule at
most doubles the maximum).  Thus for strings of length `N`:

- `min_slp_size >= ceil(log2 N)` (length bound);
- counting+length worst-case lower bound for all `2^N` strings is
  `max(G(2^N), ceil(log2 N))`; exact finite values:
  N=6,8 -> 3; N=9 -> 4; N=12 -> 4; N=15,16 -> 5; N=20,24 -> 6; N=32 -> 8.
- For one fixed rule's `2^w` distinct diagrams of length `N=w*h`, the
  worst-case diagram has `min_slp_size >= max(G(2^w), ceil(log2 N))`:
  shapes 4x2 -> 3; 4x3 and 3x3 -> 4; 5x3, 4x4, 8x2 -> 4; 6x4 and 8x4 -> 5.
  (The observed minimum exact sizes at 4x2, 3x3, 4x3 are 3, 4, 4 and RePair
  minimum at 8x4 is 5; these finite matches are observations, not a theorem
  that the bound is always attained.)
- Fraction bound: among all `2^N` length-N strings, at most `B(g)/2^N` have
  `min_slp_size <= g` (and exactly zero if `2^g < N`).  Examples:
  for N=12, at most `B(4)/4096 = 15016/4096` (trivial cap 1; not informative);
  for N=32, at most `B(6)/2^32 = 25,935,016 / 4,294,967,296 = 0.006038...`
  have exact minimum <=6; at most `B(7)/2^32 = 0.384552...` have minimum <=7;
  at N=32 least 61.54% of all 32-bit strings require g>=8 by counting alone.
  These are finite exact bounds, not asymptotic estimates.

### Lemma 2 (entropy lower bound for injective codes; proved)

For `M` distinct objects assigned distinct binary codewords, the expected
length under the uniform distribution is at least `log2 M` bits and the
worst-case length is at least `ceil(log2 M)` bits (standard counting/Shannon
argument: fewer than `M` strings have length `< log2 M`).  Consequently, for
each fixed rule and shape the full-diagram ensemble has `M = 2^w` distinct
diagrams (row 0 retained), so any lossless code of full diagrams has average
and worst-case length at least `w` bits, independent of the rule.  If only the
evolved suffix (rows 1..h-1) or final row is encoded, the exact image size
`M_suffix <= 2^w` or `M_final <= 2^w` gives the corresponding lower bounds
`ceil(log2 M)`; non-surjective and constant rules can have much smaller image.
Exact image sizes are stored in `results.json` under `entropy_bounds`.

### Lemma 3 (finite bit-encoding boundary of the declared grammar code; proved finite)

For the declared enumerative code, strict bit saving over an explicit N-bit
string requires some `g` with both `2^g >= N` (length feasibility) and
`enum_code_bits(g) < N`.  Exact checks over `g=1..24` give:

| N | min g for length | max g with enumbits<N | strict bit saving possible? |
|---:|---:|---:|---|
| 8,9 | 3,4 | 1,1 | no |
| 12 | 4 | 2 | no |
| 15,16 | 4,4 | 3,3 | no |
| 20,24 | 5,5 | 4,4 | no |
| 32 | 5 | 6 | yes, g in {5,6} (24 or 30 bits) |

This is an exact finite statement about the declared code, not a proof that no
custom code can be shorter.

### Lemma 4 (finite RePair non-optimality certificate; exact finite enumeration)

Under the declared deterministic RePair tie-break, exhaustive enumeration of
all binary strings up to N=9 (N<=6 exhaustive grammar enumeration, N=7,9 ILP,
N=8 exhaustive; cross-checks 0 mismatches) gives zero RePair-vs-exact gaps for
N=2..5 and first gaps at N=6:

- `100010`: exact min SLP size 4 (`X1=10, X2=X1 0, X3=0 X1, X4=X2 X3`);
  RePair makes 1 rule `2->00`, final sequence length 5, `equiv_size = 5`.
- `101000`: exact min 4; RePair `equiv_size = 5`.

Gap counts by length: N=2..5: 0; N=6: 2 of 64; N=7: 9 of 128; N=8: 30 of
256; N=9: 60 of 512.  This is a certified finite counterexample to the claim
that deterministic RePair always returns a minimum grammar; it is not a
worst-case approximation ratio.  On CA ensembles with exact minima, RePair is
strictly worse on 164/2048 = 8.01% of diagrams at 3x3, 576/4096 = 14.06% at
4x2, and 770/4096 = 18.80% at 4x3.

### Exactness of the ILP formulation (proved for the model)

Every nonterminal of a reduced binary grammar derives a distinct substring of
the target string; a split of a substring is a prefix/suffix decomposition into
shorter substrings; every selected non-root substring must be used in at least
one selected split of a longer selected substring, and lengths strictly
increase, so following parent links must reach the root.  The 0/1 ILP encodes
`y_v` (substring selected), `z_{v,a,b}` (split selected), equality
`y_v = sum_{splits of v} z`, use constraints for non-root substrings, and
implications `z <= y_parent, y_operand`.  All unique strings solved in the
full scan returned `certified_optimal=True` (verified expansion, solver status
optimal, zero MIP gap, dual bound > size-1, selected count equals extracted
rule count).  The solver library (SciPy/HiGHS) is a computational dependency,
not a mathematical certificate independent of its correctness; finite
cross-checks against exhaustive grammar enumeration are the independent check.

## 4. All-string exact minimum-SLP distributions and counting comparison

- N=8 universe (all 256 binary strings): exact min-size distribution
  `{3:4, 4:38, 5:134, 6:80}`, min 3, max 6, sum 1314, mean 5.132812.
  Computed by exhaustive grammar enumeration up to 6 rules and independently
  cross-checked by ILP on all 256 strings: 0 mismatches.
- N=9 universe (all 512 strings): exact min distribution
  `{4:24, 5:184, 6:248, 7:56}`, min 4, max 7, sum 2896, mean 5.65625.
  Computed by ILP; exhaustive enumeration up to 6 rules covers 456/512 strings
  with 0 mismatches (the remaining 56 require >6 rules; exhaustive up to 7
  rules was not run in Python because state space is large).
- Counting bound vs observed exact counts at N=8: `B(2)=40`, `B(3)=616`, ..., so
  the syntactic counting bound (`max g >= 3`) is valid but loose: observed max
  is 6, while `B(3)=616` already exceeds the 256-string universe (the bound is
  vacuous above the universe size).  This is expected for tiny N and is
  exactly why no asymptotic claims are extracted.

## 5. Exact minimum SLP across all 256 rules and small CA shapes

All 256 rules x all `2^w` initial states were solved exactly (unique strings
deduplicated; all certified optimal with grammar verification):

| shape | N | unique strings | diagrams | exact min histogram (g:count) | min | max | mean | mean/(N-1) | RePair nonoptimal |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|
| 4x2 | 8 | 204 | 4096 | 3:384, 4:512, 5:2176, 6:1024 | 3 | 6 | 4.9375 | 0.705 | 576/4096 = 14.06% |
| 3x3 | 9 | 192 | 2048 | 4:504, 5:320, 6:1072, 7:152 | 4 | 7 | 5.425781 | 0.678 | 164/2048 = 8.01% |
| 4x3 | 12 | 938 | 4096 | 4:400, 5:234, 6:1472, 7:1108, 8:870, 9:12 | 4 | 9 | 6.451660 | 0.587 | 770/4096 = 18.80% |

Class means (mean exact `g` over all rule x initial diagrams):
- 4x2: constant 5.125, single_variable 4.729, affine_multi 4.953, degree2
  4.944, degree3 4.938.
- 3x3: constant 5.375, single_variable 5.250, affine_multi 5.531, degree2
  5.429, degree3 5.426.
- 4x3: constant 6.188, single_variable 6.208, affine_multi 6.703, degree2
  6.456, degree3 6.447.

Representative rule means at 4x3: rule 204 (identity) 4.75 [min 4 max 5];
rule 76 5.125; rule 205 5.125; rule 170 6.125; rule 240 6.25; rule 0 6.1875;
rule 102 7.125; rule 90 6.75; rule 150 6.0; rule 30 6.5625; rule 110 6.75.
Lowest exact-mean rules at 4x3: 204, 76, 205, 200, 236, 77, 232, 132, ...
Highest exact-mean rules at 4x3: 83 (7.5), 53 (7.5), 103 (7.4375), 25
(7.4375), 119 (7.3125), 101 (7.3125), 91 (7.3125), 89 (7.3125), ...
At 4x2 highest are 3,17,63,119 (5.5) and at 3x3 highest includes rule 105
(6.5, affine_multi), 127, 1 (6.375).  Rule 76 and 205 are degree-3 but are
near center-copy (their truth tables differ from a single-variable projection
on few inputs), which explains their low grammar cost; ANF degree alone does
not order compressibility.

Exact bit-cost check: in all three exact shapes, `min enum_code_bits(g)` is 13
(4x2), 19 (3x3), 19 (4x3), and `instances_with_exact_enum_bits_below_N = 0`
for all shapes: structural rule count is below N but this grammar bit encoding
never beats the explicit N-bit string for N<=12.

## 6. RePair and dyadic block-DAG exact distributions across shapes

All 256 rules x all `2^w` diagrams; histograms/per-rule data are in
`data/results.json`.  Summary (`RePair mean/max` are `equiv_size`; `DAG
mean/max` are internal nodes; full unshared internal nodes = N-1):

| shape | N | unique strings | RePair mean | RePair min/max | RePair no-sharing (=N-1) | DAG mean | DAG min/max | DAG no-sharing |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 4x2 | 8 | 204 | 5.085938 | 3/7 | 64 / 4096 | 5.3125 | 3/7 | 384 / 4096 |
| 4x3 | 12 | 938 | 6.677734 | 4/9 | 0 / 4096 | 7.070312 | 4/9 | 0 / 4096 |
| 5x3 | 15 | 2536 | 8.258057 | 5/11 | 0 / 8192 | 10.761719 | 8/12 | 0 / 8192 |
| 4x4 | 16 | 1166 | 7.691650 | 4/12 | 0 / 4096 | 7.892578 | 4/11 | 0 / 4096 |
| 8x2 | 16 | 16844 | 8.919083 | 4/12 | 0 / 65536 | 9.703369 | 4/11 | 0 / 65536 |
| 6x4 | 24 | 8068 | 10.801880 | 5/16 | 0 / 16384 | 14.447754 | 6/19 | 0 / 16384 |
| 8x4 | 32 | 41198 | 13.519455 | 5/19 | 0 / 65536 | 14.294861 | 5/19 | 0 / 65536 |

- Literal zero-sharing failure (`RePair equiv = N-1` or DAG internal = N-1)
  occurs only in the smallest shape 4x2 (RePair 1.56%, DAG 9.375%); for every
  shape N>=12 in the scan, zero diagrams show zero sharing.  So for these
  finite CA rectangles, canonical grammar/DAG compression never fails
  completely at N>=12; compression is partial/sublinear relative to unshared
  N-1, with mean ratios e.g. RePair 0.436 at 8x4 and DAG 0.461 at 8x4.
- Worst RePair mean rules at 8x4: 60 (15.953), 101 (15.879), 89 (15.852), 195
  (15.797), 45 (15.688), 147 (15.660), 75 (15.652), 153 (15.645), 110
  (15.641), 149 (15.637).  Lowest: 204 (8.117), 76 (9.305), 205 (9.328), 200
  (10.266), 236 (10.270), 68 (10.523), 221 (10.527), 77 (10.547), 0 (10.625),
  255 (10.652).
- Class means at 8x4 (RePair): constant 10.639, single_variable 11.603,
  affine_multi 15.533, degree2 13.487, degree3 13.557.  At 4x4/5x3/6x4
  affine_multi also has the highest mean (e.g. 4x4 8.32 vs ~7.7 overall);
  chaotic-looking degree2/3 rules dominate the very top, while simple
  single-variable/constant rules dominate the bottom except that constants
  are not the lowest because the arbitrary initial row still has to be
  represented structurally.
- DAG internal nodes at 8x4: means by class constant 11.855, single_variable
  12.758, affine_multi 15.542, degree2 14.301, degree3 14.322; range 5..19 vs
  full 31.  The canonical dyadic DAG compresses every 8x4 CA diagram in the
  scan (max 19/31 = 0.613 of full internal nodes).
- Bit-level check: for shapes N=8,12,15,16,20,24 no RePair instance has
  `enum_code_bits(equiv_size) < N` (0 instances); at 8x4 (N=32) 960/65536
  instances (1.46%) and 40/41198 unique strings have RePair grammar bit code
  <32 (equiv sizes 5 or 6).  Since RePair gives a valid upper bound, those 960
  instances are certified bit-compressible under the declared code; the rest
  are not certified either way by RePair alone.  Counting bound at N=32 says
  at most 0.604% of *all* 32-bit strings can have exact min<=6, so even this
  finite CA ensemble is biased toward structured diagrams (only 41,198 unique
  strings out of 2^32, and some rules like 0/255/204 generate many colliding
  low-complexity diagrams).

## 7. Transducer shared-ROBDD exact distributions

Fixed natural variable order `x_0..x_{w-1}`, all 256 rules, widths 3..8:

| w | explicit table bits | internal min | internal max | internal mean | dd bits min/max | rules with dd_bits < explicit |
|---:|---:|---:|---:|---:|---:|---:|
| 3 | 24 | 0 | 11 | 8.250 | 3 / 122 | 2 |
| 4 | 64 | 0 | 16 | 12.179688 | 4 / 212 | 14 |
| 5 | 160 | 0 | 21 | 15.875 | 5 / 298 | 38 |
| 6 | 384 | 0 | 26 | 19.523438 | 6 / 368 | 256 |
| 7 | 896 | 0 | 31 | 23.171875 | 7 / 507 | 256 |
| 8 | 2048 | 0 | 36 | 26.820312 | 8 / 588 | 256 |

- Constants 0,255 have internal nodes 0; all six single-variable rules have
  internal nodes exactly `w`; class means at w=8: constant 0, single_variable 8,
  affine_multi 24.5, degree2 27.482, degree3 27.688.
- Finite observed pattern: `internal_max = 5w-4` for every w=3..8; for w=4..8
  the maximum is attained by the same 12 rules
  `{24,41,66,97,107,121,134,148,158,189,214,231}`, all degree2/3 nonlinear
  rules.  At w=3 the maximum rules are a different set (ring wrap degeneracy).
  This is a finite observation over w<=8, **not** an asymptotic law.
- Transducer-DAG bit compression has an exact finite threshold under the
  declared encoding: only 2 rules beat the explicit table at w=3, 14 at w=4,
  38 at w=5, then all 256 at w>=6 (driven by exponential table growth vs
  linear-size local CA OBDD).  This is compression of a *shared transducer
  representation*, distinct from compressing one spacetime diagram: the local
  rule itself is an O(w) description, so the table-vs-DAG comparison is not
  evidence about diagram incompressibility.
- Sharing across output bits is real: e.g. w=8, rule 150 has 34 shared
  internal nodes vs separate node sum 56; rule 102 has 22 vs 40; constants
  0 vs 16.  `per_rule` stores both.

## 8. Entropy image profiles

- Every rule/shape has `diagram_image_size = 2^w` exactly (row 0 retained), so
  full-diagram entropy lower bound is exactly `w` bits for every rule; the
  leaned-on counting/entropy bound is universal despite dynamics.
- Evolved suffix (`rows 1..h-1`) and final-row image sizes vary sharply across
  rules; e.g. 4x2: final image size 1 for 2 rules (constants 0,255), 16=2^4
  for 8 rules, 12 distinct image sizes over the 256 rules; 8x4: final image
  size 1 for 6 rules, 256 for 8 rules, 31 distinct sizes; suffix image size
  for 4x2 is 1 for 2 rules and 16 for 8 rules.  Exact per-rule image sizes
  and `ceil(log2 image_size)` bounds are in `entropy_bounds`.
- For all widths 3..8 all 256 ring rules induce distinct global one-step maps
  (`distinct_maps = 256`, class-size histogram `{1:256}`), so there is no
  rule collapse hiding rule entropy at these widths.
- The full-diagram entropy bound (`w` bits) is consistent with observed
  grammar bit lengths (minimum enumerative bits 13..19 at N=8..12, all >w);
  this is a weak universal bound, as expected; the per-rule suffix/final
  bounds are sharper only when the initial row is not part of the object.

## 9. Phase findings (finite, exact)

1. **No literal grammar/DAG failure for N>=12 in this scan.**  Both RePair and
   dyadic DAG always find some repeated structure; zero-sharing instances are
   confined to 4x2 (64 and 384 of 4096).  Hence "grammar compression fails"
   cannot be claimed as a binary event at these finite shapes; the exact
   observable is a distribution of rule-count ratios and a bit-encoding
   boundary.
2. **Exact bit-encoding phase boundary.**  For the declared enumerative SLP
   code, no string of length N<=24 can be strictly shorter than N bits (length
   bound + code-size check); at N=32 only `g in {5,6}` can save bits.  Exact
   minimum-SLP bit codes for CA shapes 4x2/3x3/4x3 are all above N; at 8x4,
   RePair certifies 960/65536 instances (40/41198 unique strings) below 32
   bits.  This is a concrete small-shape phase in representation cost, not an
   asymptotic claim.
3. **Rule-class ordering is not ANF degree.**  Single-variable rules have the
   lowest exact min-SLP class mean at 4x2 and 3x3 (at 4x3 constants are
   slightly lower: 6.1875 vs 6.2083, while individual rule 204 is lowest at all
   three exact shapes); affine multi-variable rules have the highest mean at
   4x3 (6.703 vs 6.45 overall) and at 4x4/5x3/6x4/8x4 RePair (e.g. 8x4: 15.533
   vs 13.519 overall), while some degree-3 rules (76,205) are among the lowest
   because they are near center-copy and some degree-2/3 rules are among the
   highest.  Constants are not the lowest structural grammar class at 4x2/3x3
   because the initial row still varies arbitrarily.
4. **Transducer DAG phase.**  Shared ROBDD internal max grows as `5w-4` on
   w=3..8 and the same 12 nonlinear rules attain it for w=4..8; dd bit cost
   beats the explicit table for 2/256 rules at w=3, 14 at w=4, 38 at w=5, and
   all 256 at w=6..8.  Fixed natural order is part of the declaration; the
   order dependence is not optimized away.
5. **Hardness / heuristic gap phase.**  Exact RePair non-optimality first
   appears at N=6 (2 strings), then 9/128 at N=7, 30/256 at N=8, 60/512 at N=9;
   on exact CA shapes RePair is strictly non-optimal on 8.01%..18.80% of
   diagrams.  This is finite evidence that greedy grammar inference is not an
   exact minimum, not an approximation-ratio theorem.

## 10. Complexity and hardness

- **Smallest grammar / minimum SLP (externally cited, not reproved here).**
  Charikar, Lehman, Liu, Panigrahy, Prabhakaran, Sahai and Shelat, "The
  smallest grammar problem", IEEE Transactions on Information Theory 51(7)
  (2005), 2554-2576, establish NP-hardness of the smallest grammar problem and
  rule out approximation within a constant factor unless P=NP; we rely on the
  published theorem and do not reprove it.  The decision version "is there an
  SLP of size <= g generating s" is in NP (a grammar of size <=g is a
  polynomial-size witness and expansion is polynomial); together with
  NP-hardness it is NP-complete.  Our exact solver is an exponential
  branch-and-bound/MILP procedure for small N, not a polynomial algorithm.
- **Minimum arbitrary concatenation DAG is at least as hard as SLP.**  An
  arbitrary hash-consed binary concatenation DAG over a string can represent
  any binary SLP, so minimum-DAG minimization over arbitrary splits inherits
  the same NP-hardness by the citation above.  Our `dyadic_block_dag` is a
  canonical fixed-split hash-consing construction, computable in linear time
  in the rectangle size; no minimum-DAG claim is made for it.
- **ROBDD variable ordering (externally cited, not reproved here).**  Exact
  reduction for a fixed variable order is canonical and polynomial-time in
  the truth-table size; optimizing the variable order of an OBDD is NP-hard
  (Bollig and Wegener, "Improving the variable ordering of OBDDs is
  NP-complete", IEEE Transactions on Computers 45(9), 1996).  Our ROBDD
  results are for the fixed natural order and make no order-optimization
  claim.
- **Finite heuristic counterexample (proved by exhaustive finite search).**
  Deterministic RePair is not optimal already at length 6 (`100010`,
  `101000`, exact 4 vs RePair 5), with zero gaps for N<=5 (Section 3 Lemma 4).
  This is a certified minimal counterexample to exact-optimality of RePair
  under the declared tie-break, not a hardness proof for general RePair.
- **Caveat on citations.**  The external theorem statements are cited at the
  bibliographic level from the literature; exact theorem numbers/URLs are
  owned by the source-audit lane.  They are not formalized here; the lane's
  own proved results are the finite counting/entropy lemmas and finite
  enumeration certificates.

## 11. Negative/collapse results preserved

- Full-diagram counting entropy is rule-independent (`2^w` distinct diagrams
  for every rule because initial row is retained), so entropy lower bounds
  cannot separate rule classes for full diagrams; separation only appears in
  evolved-suffix/final image sizes.
- ANF degree/affine class is not a monotone predictor of grammar size
  (affine_multi can be worst; degree-3 near-copy rules can be among best).
- RePair and dyadic DAG have zero complete-failure instances at N>=12; a
  statement "chaotic rules are incompressible by grammar/DAG at small shapes"
  is refuted for this scan (they are structurally shorter than N-1).
- The tiny counting bound is loose at N=8 (observed max 6 vs bound 3); no
  exponent or asymptotic compression law is inferred from these finite sizes.
- The MILP solver is an external numerical/library dependency; all reported
  optima have verified grammar witnesses and finite cross-checks, but an
  independent theorem-prover certificate is not included.

## 12. Reproduction, hashes, and open risks

- Full data: `python3 -m experiments.r5b_incompressibility.run_scan --mode full
  --workers 32` (about 2 minutes; 938 unique N=12 ILP solves dominate).
  Results are deterministic (no timestamps/timings in `results.json`;
  multiprocessing results are sorted before aggregation).
- Manifest: `data/manifest.json` records SHA-256 of `results.json` and source
  files; tests verify these hashes.
- Open risks:
  1. External hardness citations are not independently rederived here; source
     audit lane should confirm exact theorem numbers/factors.
  2. Exact SLP minimality for N>=12 relies on SciPy/HiGHS branch-and-bound with
     zero-gap/dual-bound checks; different solver versions could be tested,
     though witness reconstruction is independent of solver internals.
  3. ROBDD size is order-dependent and only the natural order is computed;
     best/worst order distributions are open (order optimization is NP-hard).
  4. RePair is one particular deterministic heuristic; other grammar
     compressors (LZ77, greedy longest-repeat, optimal alphabetic SLP) may
     yield different finite distributions.
  5. All shapes are small (N<=32, w<=8); finite patterns such as `5w-4` and
     the N=32 bit boundary are observations, not asymptotic theorems.
  6. Causal/transducer bridge: these are static spacetime-string / global-map
     representation sizes; no claim is made that they lower-bound physical
     causal memory or static tensor rank without a separate bridge proof.
