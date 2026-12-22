# Lane B4 — Round 8: independent adversarial audit of target B (Rule-110 / nonlinear hardness)

**Status labels:** `proved`, `independently reproduced`, `numerically supported`,
`conjectural`, `refuted`.

## 0. Objective, scope and method

Independently attack the Round-7/7B target-B claims for compressed CA
prediction, focusing on the seams named in the Round-8 brief:

- fixed-vs-input rule;
- q-ary encoding vs single-cell binary radius-one;
- periodic background / seed uniformity;
- binary vs unary `T`;
- SLP wrapper and grammar-description seed;
- target-cell / horizon mapping;
- reduction correctness.

The audit implements fresh, bounded, exact integer/boolean checks with its own
reference implementations (binary rule/ring simulation, shrinking window, TM
step, q-ary CA rule, SLP expansion/depth, description parser, Wang tile
enumeration) and cross-checks the committed Round-7/7B modules on small
instances. No floating point, wall-clock, random sampling, or asymptotic
exponent fit is used. Bounded checks validate implementations and wrappers;
they are not proofs of complexity classes or external citations.

Files:

- `experiments/round8_rule110_adv/audit_checks.py` — independent implementations and six core batteries;
- `experiments/round8_rule110_adv/b3_audit.py` — independent follow-up audit of B3's BlockCA hardness claim;
- `experiments/round8_rule110_adv/run_all.py` — writes `data/results.json` + `manifest.json`;
- `experiments/round8_rule110_adv/claims.tsv` — claim ledger;
- `tests/test_round8_rule110_adv.py` — committed-results/manifest and spot checks.

Reproduce:

```bash
python3 -m experiments.round8_rule110_adv.run_all
python3 -m pytest -q tests/test_round8_rule110_adv.py
```

Committed result: **211,015 checks, 0 failures** across seven batteries:
`rule_axis` 84,598; `qary_encoding` 7,145; `horizon_target` 19,144;
`periodic_seed` 21,825; `slp_wrapper` 5,372; `reductions` 1,471; and the
follow-up `b3_audit` 71,460 (see Section 2.8).

---

## 1. Verdict summary

| Topic | Verdict | Key evidence |
|---|---|---|
| Fixed-vs-input binary rule | **pass** (bounded) | 256 distinct tables; wrapper agreement; 8 linear / 16 affine / 16 L-permutive / 16 R-permutive / 4 bipermutive; orbits 8/36/44; Rule-110 orbit `{110,124,137,193}`, Rule-30 orbit `{30,86,135,149}` disjoint |
| q-ary TM→CA encoding | **pass** (local); binary lift **open** | 6 TMs, 443 encoded configurations, 3,976 `q^3` table triples, one-step/3-step traces and absorbing halts match; q-ary ≠ single-cell binary radius-one without a gadget |
| Binary/unary `T` | **pass** for formulas/upper bounds; hardness **conditional/open** | memoized cone `E=sum min(N,2j+1)`, `I=min(N,2T+1)`; algorithm evals `T^2` no-wrap / `N*T` wrap; unary `T` bits `=T` vs binary `k+1` at `T=2^k`; EXPTIME-hardness route needs unmaterialized fixed UTM |
| Periodic background / seed | **pass** for pure periodic collapse; **refuted** literal seed-nonperiodicity; H1 uniformity **open** | all-256-rule periodic collapse (21,504 rows); minimal counterexample `seed=[0,1,0,1]`, `pad=0`, `width=4` → pure periodic period 2; refined lemma verified over 180 rows; H1 phase-uniform blocks unverified |
| SLP wrapper | **pass** for size/depth/query/replacement bounds; **refuted** description seed as self-contained | exhaustive words `N<=7`; doubling `N=2^(g-1)`; 150 node-list grammars parse back given `g`; but description omits root/`g`/header: root collision with words `[0]` vs `[0,1]` |
| Target-cell / horizon mapping | **pass** | centered window at `N=2T+1` (10,752 rows), rotation `N>2T+1`, CVP `output_pos`/`steps_to_halt`, sweep target 0 at `T=N`; `N=1` sweep boundary excluded |
| Reduction correctness | **pass** (bounded); H1 **open** | fresh CVP circuits through TM→CA; sweep DFAs over all binary words `N=2..5`; Rule-110 Wang cylinders; H1 glider/ether gadget absent |
| Rule-110 local structure | **pass** | non-affine, neither permutive, `f(0,0,0)=0`; ether `(preperiod,period)=(0,7)`; Rule-30 ether `(51,1428)` |
| B3 BlockCA hardness claim | **conditional pass with gaps; target-B wording only partially satisfied** | independent encoding/no-go/recoding checks pass; H-UTM under-specified; abstract F_U not materialized; nonlinearity of F_U unproven (degenerate compiled TM rule is affine degree 1); BlockCA(b≥2) is not single-cell binary radius-one |

---

## 2. Findings in detail

### 2.1 Fixed-vs-input rule (pass, bounded)

- All 256 truth tables `f_r(l,c,h)=(r>>(4l+2c+h))&1` are distinct.
- Fixed-rule prediction and an explicit 8-bit rule-as-input wrapper agree on
  every checked triple and on all exhaustive small ring/cone comparisons
  (all 256 rules, `N=1..3`, all rows, `T=0..2`, all targets).
- Structural counts reproduce fresh: 8 GF(2)-linear rules
  `{0,60,90,102,150,170,204,240}`; 16 affine; 16 left-permutive; 16
  right-permutive; 4 bipermutive `{90,105,150,165}`; orbits sizes 8/36/44.
- Reflection/complement prediction-transfer identities verified over all
  rules, `N=1..3`, all rows, `T=0..1`; Rule-110 orbit
  `{110,124,137,193}`, Rule-30 orbit `{30,86,135,149}` disjoint.
- **Scope note:** “rule-in-input has the same complexity class as the union
  over 256 fixed rules” is a finite-union argument, not a finite test. The
  bounded checks support the implementation, not the complexity statement.
- `q^3` rule-table indexing is exact for `q=2,3,4`; q-ary table size is
  polynomial when `q` is part of a compiled TM instance, but a **fixed**
  universal q-ary rule has an unmaterialized constant table (see 2.2).

### 2.2 q-ary encoding vs single-cell binary radius-one (pass local; open lift)

Fresh implementation of `q=A+A*Q`, plain/head encoding, and the local rule
`tm_ca_step_symbol` was compared with Round-7B over six deterministic total
TMs (including `A=1,Q=1`, `A=3,Q=3`, move `0/+1/-1`, halting transitions):

- 3,976 `q^3` table triples matched exactly;
- 443 encoded configurations (all tapes/heads/states for small widths,
  including halting starts) matched one-step and up-to-3-step decoded TM
  configurations (tape, head, state);
- halting heads are absorbing on all checked configurations;
- encode/decode is injective over every symbol `0..q-1`, plain symbols carry
  no head, head symbols carry one state.

**Open:** this is a q-ary compiler. It does not make a q-ary CA a single-cell
binary radius-one CA; a block-simulation gadget for a fixed universal q-ary
rule is still absent. No local check supports the binary Rule-110 lift
`H110-ring`; that remains conjectural.

### 2.3 Binary vs unary `T` (pass formulas/upper bounds; hardness external)

- Memoized backward-dependency counts match exactly:
  `E(N,T)=sum_{j=0}^{T-1} min(N,2j+1) <= T^2` and `I(N,T)=min(N,2T+1)` for
  `N=1..8`, `T=0..6`. The implemented shrinking-window algorithm separately
  uses `0` evals at `T=0`, `T^2` evals when `2T+1<N`, and `N*T` when
  `2T+1>=N` (verified in the rule-axis/cone checks). These two counts agree
  only in the no-wrap case; do not conflate them on small rings.
- Unary/binary `T` arithmetic checks: at `T=2^k`, unary encoding has `T` bits,
  binary has `k+1` bits, no-wrap window `2T+1`, cone `T^2`; table recorded for
  `k=1..8`.
- Membership reasons for `M2` (SLP+unary in P) and `M4` (SLP+binary in
  EXPTIME) reproduce on bounded instances and follow from the formulas.
- **Open/external:** the EXPTIME-hardness theorem for a fixed q-ary universal
  rule depends on a fixed universal TM whose compiled rule table is not
  materialized or checked here. Fixed binary Rule 110 with binary `T` remains
  conditional on `H110-ring`.

### 2.4 Periodic background / seed uniformity (pass + refuted literal)

- Pure periodic collapse `F_N(block^k)=(F_p(block))^k`: verified for all 256
  rules on blocks of period `p=1..3`, repeats `2..3`, `T=0..2`, all positions
  (21,504 equality rows, 0 failures).
- Exponential-width periodic SLP (`N=2^20`, period 2) cone query at `T=4`
  uses 9 initial queries and 16 rule evaluations and matches the 2-ring orbit.
- **Minimal counterexample (refutation of literal claim):** the Round-7B
  objection “Seed plus repeated blank is ... not purely periodic” is false as a
  universal statement. With `slp_seed_padding(seed=[0,1,0,1], pad=0, width=4)`
  the row is `(0,1,0,1)`, which has minimal period 2 and is purely periodic.
  A constant counterexample is `seed=[0,0], pad=0, width=4` → `(0,0,0,0)`.
  The Round-7B witness `seed=[1,0,1], width=16` (`minimal_period=16`) still
  passes as stated.
- **Corrected lemma (proved, bounded-verified):** if `width >= 2*|seed|`, then
  `seed || pad^(width-|seed|)` is purely periodic (with a divisor period
  `< width`) iff every seed symbol equals `pad`, in which case the row is the
  constant row (period 1). Proof: any proper divisor period `p <= width/2`;
  the last block of length `p` lies entirely in the pad tail, so the repeated
  block is all `pad`, forcing every seed symbol to be `pad`. Verified over 180
  configs (`|seed|=1..4`, both pads, widths `2|seed|..2|seed|+2`).
- Rule-110 14-cell ether `00010011011111`: `(preperiod,period)=(0,7)` fresh
  verified; Rule-30 ether: `(51,1428)`. Rules with `f(0,0,0)=0` fix the
  all-zero row (128 rules checked).
- **Open:** H1’s periodic-block uniformity for Cook’s compiler (identical
  repeated blocks up to computable phase, explicit target formula) is not
  verified. The seed+padding rows used in the exponential-width reduction are
  non-pure only when the seed is nonconstant and padding is large; a reduction
  must ensure the encoded machine/input seed is not all pad.

### 2.5 SLP wrapper (pass bounds; refuted self-contained description seed)

- Balanced `from_word` for all binary words `N=1..7`: expansion exact, node
  count `<=2N-1`, depth `<=ceil_log2(N)+1`, every point query returns the
  right symbol and inspects at most `depth` nodes.
- Doubling chains `g=1..12`: exactly `g` nodes, length `2^(g-1)`, queries
  inspect `g` nodes; matches `max_length_for_size`.
- `repeat(k)` for `k=1..32`: exact length/expansion and node bound.
- `slp_seed_padding`: exact expansions over 178 small configs, node-count
  bound, width=`2^30` point queries without expansion, width<seed rejected.
- `slp_replace_leftmost`: for all binary words `N=1..6` and a shared-subtree
  `cat(X,X)` source, expansion replaces only the first symbol, length is
  preserved, and target node count `<= g+depth(source)` (hence `<=2g`).
- **Description encoder pass (limited):** `encode_slp_description` marker and
  length formula `1+3*T+(2+2*ref)*C` hold, and a fresh parser recovers every
  node list given `g` on all 150 canonical binary node-list grammars of size
  `g<=4` (plus non-binary symbols rejected).
- **Refutation of self-contained seed:** the encoder records only the node
  list; it omits the root reference, the node count `g`, and the length/ref
  header (even though `ref=max(1,ceil_log2(g))` depends on `g`). Minimal
  counterexample: builder with nodes `[sym0, sym1, cat(0,1)]`; setting
  `root=2` generates `[0,1]` and setting `root=0` generates `[0]`, but
  `encode_slp_description` and `slp_description_stats` are identical in both
  cases (13 bits, `[1,1,0,0,1,0,1,1,1,0,0,1,0]`). A universal TM given only
  the padded seed cannot reconstruct the root or `g`/`ref_bits`. Fix:
  restore the Round-7 declared root reference + header (or include `g`/root in
  the seed format) before claiming the compressed-membership wrapper is
  verified. This does not refute the abstract PSPACE/EXPTIME theorem, but it
  refutes the local claim that the committed encoder is a complete grammar
  description seed.

### 2.6 Target-cell / horizon mapping (pass)

- Centered-window equivalence: ring width `N=2T+1`, target index `T`, `T=0,1,2`,
  all 256 rules and all `2^N` rows: ring prediction equals the open-line
  shrinking window (10,752 rows, 0 failures). External cells beyond the window
  cannot affect target `T` at time `T`.
- Rotation equivalence for `N>2T+1`: selected rules `{0,30,90,102,110,150,170,204}`
  on all rows `N=4,T=1` (targets 0,2) and `N=6,T=2` (targets 0,3) match the
  rotated window prediction (1,280 checks).
- Fresh CVP circuits `{not1,nand2,or2,xor2,copy_not,and_or_not}`: compiled
  tape length `= n_inputs+n_gates`, `output_pos=tape_length-1`,
  branch-independent `steps_to_halt` observed on every input, and direct /
  TM / independent q-ary CA at `(output_pos, steps_to_halt)` all match
  (20 input assignments).
- Sweep DFA: target cell 0 at `T=N=|w|` matches DFA final state for all binary
  words `N=2..5` for parity and mod-3 DFAs (120 words), including a
  shared-terminal hash-consed source SLP.
- Boundary witness: `N=1` sweep reduction loses the head in one synchronous
  step (decode gives no head); `target_slp_from_source` correctly raises for
  length `<2`. This is a declared exclusion, not a hidden error.

### 2.7 Reduction correctness (bounded pass) and Rule-110 local claims

- TM→CA: see 2.2. CVP→TM→CA: see 2.6. Sweep/DFA: see 2.6. Rule-110 Wang
  cylinder width 3 height 1: all 8 bottom rows have a unique tiling and the
  top north colours equal one Rule-110 CA step.
- Rule 110 is non-affine, neither left- nor right-permutive, `f(0,0,0)=0`;
  Rule 30 is left-permutive only; orbits disjoint; ether cycles as above.
- **Open / not verified:** H1 and `H110-ring`; no explicit Rule-110
  glider/ether compiler, no phase-computable repeated block check, no
  target-cell/time formulas from Cook/Neary–Woods. The cited P-completeness
  (Neary–Woods), compressed-membership PSPACE-completeness (Lohrey), succinct
  CVP EXPTIME-completeness, and fixed universal TM existence are external
  dependencies and were not reproved here.

### 2.8 Follow-up audit of B3's BlockCA hardness claim

B3 worktree inspected: branch `pi-subagents/round8-b3-nonlinear-hardness-f19d67e-36c9-s0-t0`, commit `89d9eba`, files `experiments/round8_nonlinear_hardness/{block_ca,reductions,theorems,checks}.py`, `notes.md`, `claims.tsv`. B3's own test suite was run in that worktree:
`python3 -m pytest -q tests/test_round8_nonlinear_hardness.py` → **11 passed**; its committed results report 371,009 checks / 0 failures. Our independent implementation (`b3_audit.py`) adds **71,460 checks / 0 failures** (block_encoding 19,351; no_go 50,953; hardness_structure 1,156) and does not import B3 code.

**Passes (independent):**
- **Encoding Theorem 1:** all 256 `q=2,b=1` rules and small ring trajectories match; selected q=3,4,5,8 nonlinear rules match on small rows; valid triples stay in the q-ary alphabet; unused block codes default to 0; flatten/decode inverse exact; table-bit inequalities `qary_bits <= block_bits <= 8*b*q^3` and rule counts reproduce.
- **No-go Theorem 2 (bounded):** all 24 injective `L=2` encodings for q=3 and q=4 × all 256 binary rules (12,288 pairs) show last-bit left invariance, first-bit right invariance, witness non-commutation, and signature factorization; fixed rule `(l*c+r) mod q` fails all 256 binary rules; witness ANF degrees q=3/4 are 6/2; q=5,8 `L=3` identity samples pass; q=2,`L=1` positive boundary passes. The theorem is correctly scoped to zero-overhead one-step symbolwise codes; auxiliary-cell/time-dilation simulations are not excluded.
- **Fixed width/table and recoding:** for a fixed U, `q=A+A*Q` and `b=ceil_log2(q)` are constants, block table is fixed `2^(3b)` entries; compiled test instances q=14,30,64,66 give b=4,5,6,7. Independent CVP→TM→qary→block trajectories for 4 fresh circuits match direct evaluation; block centered-window checks pass; block seed+padding width `2^30` blocks (`2^32` bits), seed `[1,2,3]`, q=14,b=4 reproduces **64 block-SLP nodes / 70 binary-SLP nodes**, point queries exact, max bit query visits 34; bit recoding length/small expansion/rejection checks pass.
- **B3 structure/non-claim audit:** B3 does not claim a Rule-110 lift or a single-cell binary radius-one theorem; Rule-30 hardness is explicitly left open; table/rule-count separation is labeled model-level, not class-level. Those non-claims are accurate.

**Gaps / refutations / source audit:**
1. **Target-B wording verdict.** Target B asks to make fixed binary radius-one Rule-110 SLP-row binary-T hardness unconditional via H1/H110-ring, *or prove a comparable new hardness theorem for another nonlinear CA*. B3 does not do the former, and its BlockCA(b≥2) is a radius-one CA over b-bit blocks (alphabet `2^b >= 4`), explicitly not a single-cell binary radius-one CA. It is essentially a trivial block relabeling of the **already-proved Round-7B fixed q-ary universal rule theorem** (R7BH-07/08), with an abstract universal rule `F_U`. Under the **weak reading** (any fixed finite-alphabet radius-one CA; standard efficient UTM existence accepted), this is a comparable complexity-level theorem conditional on H-UTM. Under the **strong reading** (a concrete fixed nonlinear CA rule/table, or fixed binary radius-one), it is **not satisfied**: no concrete `U`/`F_U` table is materialized, and fixed binary radius-one Rule-110/elementary-rule binary-T hardness remains open/conditional on H1/H110-ring. B3's notes are mostly honest about not transferring to single-bit radius-one, but the label "another nonlinear CA" is not established (see next item).
2. **Nonlinearity of the abstract fixed block rule is unproven.** B3 verifies nonlinearity only for concrete small compiled circuit/DFA rules and bitwise Rule-30 lifts. Nonlinearity is not automatic from the Round-7B `tm_ca_step_symbol` compiler: a degenerate `A=2,Q=1` move-0 identity TM compiles to an **affine degree-1** block rule equal to the center block (our independent ANF check). Small nontrivial instances do give high degree (`not1` degree 10 matches B3; `nand2` degree 13). To call the fixed universal rule nonlinear, one must prove `F_U` nonlinear for an efficient universal `U` (or exhibit/check a concrete `U` table and its ANF degree); this is a missing proof step in B3-T4's "another nonlinear CA" reading.
3. **H-UTM is under-specified for complexity claims.** B3's H-UTM says a fixed universal TM exists that simulates `M` and writes an answer before absorbing halt. P/PSPACE/EXPTIME completeness additionally needs polynomial time/space overhead, polynomial-time encoding of `<M,x>`, answer cell at a fixed/poly target with no wrap, and a cyclic-tape boundary-marker/space encoding. Standard efficient UTMs satisfy these, and B3 notes an unverified ring re-encoding overhead, but as written H-UTM is weaker than required; the theorem is conditional on the strengthened standard-efficient-UTM version plus the unverified ring encoding.
4. **External citations not reproved:** `H-CM-PSPACE` (Lohrey 2006 Cor. 6.7) is reported, not re-read; succinct CVP/CVP P-completeness and efficient universal TM existence are standard external facts; no concrete universal rule table or universal TM transition table is committed. B3's 371,009 checks validate local encodings/small instances, not the asymptotic hardness claims.
5. **No refutation of B3's central local theorems:** we found no counterexample to Theorem 1 (block encoding), Theorem 2 (direct-simulation obstruction under its scope), or the conditional existence theorem given an efficient UTM. The strongest adversarial control is the degenerate affine compiled TM, which invalidates only the implicit "compiled rule hence nonlinear" step, not universal-rule hardness existence.

---

## 3. Strongest objections and residual risks

1. **H1/H110-ring remains the central gap.** All binary fixed-rule hardness
   for Rule 110 with binary `T`/SLP rows still rests on an unverified
   simulation lift. This audit found no counterexample to H1, but also added
   no positive gadget evidence; `H1` should stay `conjectural`.
2. **Description encoder gap.** The Round-7B compressed-membership seed is not
   a faithful self-contained grammar description (`root`, `g`, `ref_bits`
   omitted). The theorem can be repaired with a slightly larger seed format;
   the committed local “wrapper verified” claim is too strong.
3. **Literal seed non-periodicity is false.** The refined conditional lemma
   (`width >= 2*|seed|` ⇒ pure periodic iff constant pad row) should replace
   the unqualified statement in integration notes.
4. **q-ary table materialization.** Fixed universal q-ary rule tables are not
   materialized/checked; finite checks validate the compiler, not an
   arbitrary-machine universal simulation.
5. **External citations.** Neary–Woods, Lohrey, succinct CVP and fixed UTM
   existence remain external hypotheses; this lane independently reproduced
   only the local wrappers/encodings and the Rule-110 orbit/ether structure.
6. **Cone count wording.** Memoized dependency count `E=sum min(N,2j+1)` and
   shrinking-window algorithm cost (`T^2` or `N*T`) differ on small rings
   (`N <= 2T`); notes should state which object is being counted.

7. **B3 BlockCA gap.** For target B, B3 supplies a conditional block-alphabet hardness theorem, not a fixed single-cell binary radius-one or concrete nonlinear-rule theorem; H-UTM must be strengthened to an efficient UTM + verified ring encoding, and the fixed universal block rule's nonlinearity/concrete table is unverified (degenerate compiled TM rule can be affine degree 1).
8. **B3 target-B classification.** Report B3 as a block/q-ary model-level result and a direct-simulation obstruction; do not count it as resolving Rule-110/H1 or as a concrete fixed nonlinear single-cell CA theorem without the missing nonlinearity/table and efficiency hypotheses.

## 4. Recommended next experiments

1. Implement an explicit finite Rule-110 block/gadget or q-ary→binary block
   simulation and check one small TM trajectory; this is the only route to
   move `H110-ring` from conjectural to proved/refuted.
2. Fix `encode_slp_description` to include `g`/root/length header, then
   re-verify parse-back and the padded seed wrapper; add a concrete universal
   TM instance or a bounded simulation harness.
3. Reconcile Round-7/7B notes: replace the literal seed-nonperiodicity
   sentence with the refined lemma; preserve the `T^2` vs `N*T` distinction.
4. Keep the external-source audit separate; do not upgrade conditional
   EXPTIME/PSPACE claims without primary-text verification and gadget checks.
5. Strengthen B3's H-UTM to an efficient fixed UTM with polynomial time/space
   overhead plus an explicit ring/no-wrap encoding, and materialize one small
   UTM transition table (or prove nonlinearity of F_U for an arbitrary
   efficient universal U) before counting B3 as a fixed nonlinear CA theorem.
6. Decide target-B accounting explicitly: record B3 as a conditional
   block-alphabet/q-ary model result and direct-simulation obstruction, not
   as a fixed single-cell binary radius-one Rule-110/H1 resolution.
7. If a fixed block rule F_U is materialized, compute its block table and ANF
   degree directly and test the seed+padding -> block SLP path on its actual
   symbols, not only on the q=14 compiled `not1` instance.
