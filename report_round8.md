# Round 8 — selected frontier result and synthesis

**Goal:** `mxyg3lem-z1tb6w`
**Status labels:** proved, independently reproduced, numerically supported, conjectural, refuted.

## 0. One-sentence answer

For the fixed additive binary radius-one elementary cellular automata **Rules 60, 90 and 102** (and their affine complements 195, 165 and 153), single-cell prediction on an arbitrary binary-concatenation SLP-compressed row with binary time `T` and binary target cell `i` is **parity-P-hard under polynomial-time many-one reductions** on dyadic rings, the infinite zero-padded line, and open absorbing blocks with interior causal cones; consequently no deterministic `poly(g, log N, log T)`-time algorithm exists **unless `P = parity-P`** (certificate `R8-A-RULE60-90-102-OPHARD`, claim `R8A3-AB-20`).

This resolves target **(a)** of the goal in the **reduction/conditional-lower-bound** sense. It does **not** prove an unconditional time lower bound, does not resolve Rule 150/105, and leaves the Round-7 canonical-dyadic polynomial algorithm intact.

## 1. Selected frontier and exact model

**Target (a):** arbitrary-SLP additive/affine CA prediction — matching reduction/query lower bound.

| Field | Value |
|---|---|
| rule | fixed binary radius-one ECA, convention `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`; Rules 60, 90, 102; affine complements 195, 165, 153 |
| field | GF(2) |
| initial row | binary word of length `N`; hash-consed binary-concatenation SLP over terminals `0, 1`; `g` = number of distinct reachable nodes including terminals; child references and lengths implicit (`O(log N)`-bit lengths) |
| allowed SLP class | arbitrary (noncanonical-dyadic) SLP; zero blocks `0^k` encoded with `O(log k)` nodes by repeated squaring |
| parameters | binary `T`, binary target cell `i`, single-bit output `x_T[i]` |
| boundaries | A3: dyadic ring `N = 2^{m+L}`, infinite zero-padded line of row length `N`, open absorbing block when the entire backward cone lies in `[0, N-1]`; A1: zero-padded infinite line and Rule 102 |
| query/cost model | deterministic exact time in the standard bit/RAM model measured in `g, log N, log T`; Model-Q/Model-E cell-query complexity is kept separate from Model-S grammar access |
| rule uniformity | fixed rule from `{60, 90, 102}`; reduction is polynomial-time many-one in the source CNF/circuit size |
| named hypothesis | **`P != parity-P`** (equivalently `FP != #_2 P`, or parity-CNF/parity-CircuitSAT not in `P`) |
| result kind | explicit parsimonious reduction and conditional lower bound; **not** an algorithm claim |

**Why this is a matching frontier answer.** The task permits “a poly(g, log N, log T) algorithm … or a matching query lower bound/reduction.” This result gives the explicit reduction and named hypothesis required by the goal, and closes the arbitrary-SLP additive question for the binomial rules 60/90/102 in the conditional negative direction. It does not rely on failed searches or support-size counting.

## 2. Selected theorem and certificate

**Claim `R8A3-AB-20` / theorem `R8-A3-OPHARD-60-90-102` (status: proved; conditional lower bound):**

> Given a Boolean circuit `C` of size `m` (or a CNF of size `m` with clauses of size at most 3), one can construct in polynomial time an arbitrary binary-concatenation SLP `G` with `g = poly(m)` distinct reachable nodes and length `N` satisfying `log N = poly(m)`, a target cell `i` and binary time `T` satisfying `log T = poly(m)`, such that the single-cell Rule-60/90/102 output on `G` equals the parity of satisfying assignments of `C` (respectively the number of satisfying assignments of the CNF modulo 2). All three boundaries agree for the constructed instances because the backward cone is interior. Affine complements inherit hardness by XOR with a known scalar.

**Certificate:** `experiments/round8_additive_bounds/proof_certificate.json`
- certificate id: `R8-A-RULE60-90-102-OPHARD`
- schema: `round8_proof_certificate_v1`
- complete: `true` (verified by `experiments.round8_goal.certificates`)
- proof artifact: `experiments/round8_additive_bounds/notes.md` (Theorem 6.3, Lemmas 6.1–6.2, Section 12 edge repair), cross-checked against A1 `experiments/round8_additive_theory/notes.md` (Theorems 1–3, Lemma 3.1–3.4)
- terminal claim: `experiments/round8_additive_bounds/claims.tsv` row `AB-20`
- independent adversarial artifact: `experiments/round8_additive_adv/data/results.json` (lane `round8-a5-additive-adv`, claim `A5-F12`, outcome `confirmed`)
- source novelty artifact: `sources/round8_findings.md` (lane `round8-s1-source-audit`, claim `R8-C46`, verdict `partially_novel`)

## 3. Proof structure

### 3.1 Rule algebra and masks

Over GF(2), for a radius-one additive rule with Laurent polynomial `p(S) = sum_{d in D} S^d`,

`p(S)^T = product_{k: bit_k(T)=1} p(S^{2^k})`.

For Rules 60/102/90 the single-cell query is a parity over a subcube:

- Rule 60: `x_T[i] = XOR_{s subseteq T} w_0[i - s]`;
- Rule 102: `x_T[i] = XOR_{s subseteq T} w_0[i + s]`;
- Rule 90: `x_T[i] = XOR_{s subseteq T} w_0[i + T - 2s]`.

These identities give exact target-shift/time-doubling reductions between Rules 60, 90 and 102, and affine complements reduce to their linear part plus a known scalar. Support size `2^{popcount(T)}` is a property of the linear form, not by itself a query lower bound.

### 3.2 Subset-sum SLP encoding and parity reduction

A3 (Theorem 6.3; Lemmas 6.1–6.2) uses:

1. **CNF → exact subset sum**, parsimoniously, with a base-10 digit gadget:
   - one weight for each literal choice `x_i` / `¬x_i` with a digit `1` at the variable position and `1` at each clause position where that literal occurs;
   - slack weights `1` and `2` at each clause digit, target digit `4`;
   - no decimal carries (maximum selected digit ≤ 6 < 10); each satisfying assignment corresponds to one subset.
2. **Subset-sum word SLP** of length `N = 2^{m+L}` and `g = O(m(m+L))` nodes, with 1-bits at exactly `q_S B + sum_{i in S} a_i`, where `B = 2^L > max(sum a_i, target)` and `q_S` is the binary subset index. Huge zero gaps are built by repeated squaring in `O(L)` nodes per stage.
3. **Rule-60 query mask:** `T = (2^m - 1) B`, target cell `i_60 = T + target`. Rule-60 Frobenius submasks are exactly multiples `q B`, so the query XORs all row positions with low `L` bits equal to `target`; the 1-bits therefore return exactly the parity of subsets summing to `target`.
4. **Rules 90 and 102** follow by exact target/time identities (at most one extra query/time bit).
5. **Boundary check:** the entire backward cone `[target, T + target]` lies inside `[0, N-1]`, so ring, zero-padded line and open absorbing block agree; the same holds for the Rule-90/102 mapped queries.

A1 independently implements an alternate route from Boolean circuits: circuit → parsimonious 0/1 linear selector system → complement variables and base-`B` no-carry digit packing → complementary-subset sum → superincreasing-shift SLP → Rule-102 residue query `T = 2^H - L`, `i = B`. A1 and A3 agree on the common Rule-102 zero-padded-line domain and on the conditional complexity conclusion.

### 3.3 What is not claimed

- The lower bound is conditional on `P != parity-P`; no unconditional time lower bound or separation is proved.
- Rule 150 and its affine complement 105 remain openly undecided. A3's bounded subcube scan found no hardness reduction and no polynomial algorithm; this is explicitly recorded as **conjectural/open**, not hardness evidence.
- Canonical-dyadic SLPs remain polynomial-time by Round 7 (Theorem 4.1); the hard SLPs here are noncanonical-dyadic with unequal splits.
- No non-binary radius-one, q-ary, larger-radius, unary-`T`, whole-field-output, or general-rule claim is made.
- A1's `O(log N)` mask SLP alone does **not** yield a polynomial algorithm for arbitrary two-SLP inner product; bounded two-SLP replay expands positions and is not a shortcut.

## 4. Independent adversarial replication

Two independent lanes attacked the result:

- **A5 follow-up (`round8-a5-additive-adv`, commit `ea868e4`)**:
  - implemented fresh Rule-102 mask DFA/mask SLP checks (10,080 exact checks, 0 failures), residue-selection checks (3,738 checks, 0 failures), and 12 bounded circuit replays with exact parity/count matches (144 checks, 0 failures);
  - replayed A3's CNF→subset-sum→SLP chain: 654 CNF parsimony checks and 307 valid nonempty-clause CNFs with 0 mismatches across Rules 60/90/102 on ring/line/open;
  - independently reproduced the named 4-variable/3-clause instance (`N = 2^37`, `g = 178`, `M = 14`, `L = 23`, `T` bits 37, support `2^14`) and the `[1,2,4,8]` canonical-dyadic gap witness (`g = 14` versus 50 aligned dyadic blocks);
  - found two **trivial-edge implementation defects** in the initial landed code and documented them as refutations of the unqualified implementations: A3 empty-clause witness `nvars=0, clauses=[[]]` gave `target = 4 = B` (now fixed by `B > max(total, target)` and empty-formula/empty-clause handling); A1 no-gate branch omitted higher-indexed inputs (`n_inputs=2, gates=[], output_var=0`; now fixed by requiring an input output and using `num_vars = n_inputs`). After repair, both reductions pass all bounded replays.
  - Fixed follow-up verdict: both conditional hardness claims survive on the repaired domains; the repair is recorded in A1/A3 notes and claims `A1-C10` / `AB-19`.

- **X1 global follow-up (`round8-x1-global-adv`, commit `000cf3c`)**: refreshed 50-row pass/refute matrix (12 pass, 4 conditional, 4 model-dependent, 28 refute, 2 unverified); independently reproduced A1 and A3 reductions, model agreement, rule identities, boundary checks, affine complements, and no hidden mask-SLP shortcut. It also flagged the B3 fixed-block gap and C1/C4 scope qualifiers that are preserved in this report.

The certificate's adversarial block points to A5 `data/results.json` and claim `A5-F12` (`independently reproduced`).

## 5. Primary-source novelty audit

S1 (`sources/round8_findings.md`, `sources/round8_sources.md`, `sources/round8_claims.tsv`) audited targets A/B/C against primary sources:

- **Prior ingredients (not novel):**
  - Martin–Odlyzko–Wolfram 1984, Eq. (3.3): Frobenius/Lucas expansion and additive support.
  - Allouche–von Haeseler–Peitgen–Petersen–Skordev 1997, TCS 188:195–209, Theorem 1: automaticity classification for one-sided linear CA with polynomial initial conditions.
  - Rowland–Yassawi 2020, Canad. J. Math. 72:1691–1726, Theorem 3.5 / Corollary 3.15: automatic initial conditions yield automatic linear-CA spacetime on the bi-infinite line.
  - Bille et al. SODA 2011 / SICOMP 2015: SLP random access.
  - Markey–Schnoebelen 2004, IPL 90:3–6, Theorem 2: fixed-FSA SLP acceptance is PTIME-complete; Lohrey compressed DCFL membership PSPACE-complete (reported).
- **Absence found by targeted search (not a proof of absence):** no primary source was found that studies a fixed additive/affine radius-one CA with an **arbitrary SLP-compressed initial row**, binary `T`, binary cell `i`, and proves a `poly(g, log N, log T)` upper or lower bound; no prior parity-hardness reduction of this form was found.
- **Novelty verdict:** **partially novel** (claim `R8-C46`): the exact compressed-row parity reduction and conditional lower bound are the new combined theorem; the Frobenius mask/automaticity/SLP-query ingredients are prior art. Sources were recorded with versions, theorem numbers, URLs and hypotheses; fetch gaps and search-based absence are explicitly disclosed in `sources/round8_sources.md`.

## 6. Verification package and counts

- **Tests:** `1173 passed` (full integrated `pytest -q tests` after adding the selected certificate test; prior full run before that final test was 1172 passed).
- **Lean:** `lake build` succeeds for all targets including new `Round8` target: **29 build jobs**; `Round8.lean` is Mathlib-free, contains 62 theorem declarations, and the Lean test verifies every declaration and absence of `sorryAx`/extra axioms on the main theorems. The selected target-A certificate uses an explicit Lean waiver because `Round8.lean` formalizes the Track-C core, not the additive SLP reduction; the exact Python replay tests substitute.
- **Manifests:** all 16 Round-8 lane manifests are hash-verified (84 Round-8 hashes in addition to all prior-round manifests) by `tools/verify_manifests.py`; the new `Round8` Lake target is in `proofs/lean/lakefile.toml`.
- **Claim ledgers:** integrated `claims.tsv` has **1462 rows** after merging all 19 Round-8 lane ledgers and the source audit; all statuses use the five canonical labels; selected rows: `R8A3-AB-12`, `R8A3-AB-19`, `R8A3-AB-20`, `R8A1-A1-C3`, `R8A1-A1-C10`, `R8A5-A5-F11`, `R8A5-A5-F12`, `R8X1-X1-A11`, `R8SOURCE-R8-C46`.
- **Boundary/scope assertions:** `bash tools/reproduce.sh --quick` is the verification command (seed, full pytest, Lean build, manifest verification); the selected certificate's commands and exact test nodes are recorded in `experiments/round8_additive_bounds/proof_certificate.json`.
- **Installed integration:** `tools/build_claims.py` merges all Round-8 ledgers with unique `R8A1-…R8X5-`/`R8SOURCE-` prefixes; `tools/verify_manifests.py` verifies all Round-8 manifests; `tools/reproduce.sh --full` includes the Round-8 lane reruns.

## 7. Worked example (A3 named instance)

For a 4-variable, 3-clause CNF (clauses size ≤ 3):

- CNF→base-10 subset sum produces `M = 14` weights and target; `B = 2^23` (`L = 23`);
- the subset-sum SLP has `g = 178` distinct reachable nodes and length `N = 2^37`;
- query time `T = (2^14 - 1) B` has 14 set bits, trailing-ones 0, support `2^14 = 16384`;
- Rule-60/90/102 queries at their mapped target cells return the exact SAT parity (both parity-0 and parity-1 CNFs were checked) and all three coincide;
- `[1,2,4,8]` gives the smaller canonical-dyadic gap witness: `g = 14`, `N = 256`, 16 distinct length-`B` blocks, 50 distinct aligned dyadic blocks.

## 8. Most damaging counterexamples and preserved negatives

1. **A5 edge counterexamples (now repaired):** A3 `nvars=0, clauses=[[]]` gave `weights=[1,2]`, `target=4`, `B=4`; the word had ones at `{0,5,10,15}`, `N=16`, `T=12`; ring Rule 60/90/102 bits were 1 while SAT/subset parity was 0, and cones escaped the block. A1 no-gate circuit `n_inputs=2, gates=[], output_var=0` gave subset parity 1/count 1 versus circuit parity 0/count 2. Both are recorded as refutations of the initial unqualified implementations and fixed in core/notes/claims; the repaired certificate is total on empty clauses/empty formula and no-gate circuits.
2. **A1 initial surrogate bug:** an early inline prototype had a selector-ID collision (`NOT` witness mismatch); it was corrected and preserved only as a documented negative result (`A1-C7`).
3. **C4/C1:** C4 refutes unqualified observed-language/union/DC/state-quotient/marginal/observation-independent-q substitutes and shows C1's `C1-7` interface-testing equality is false as stated for finite-horizon scope; C1 survives only with its scoped fixed-context, profile-relative, qualifier-rich semantics (no universal substitutivity claim). See `experiments/round8_partial_adv/notes.md`.
4. **B4/B1/B2/B3:** B4 refutes the literal claims that seed+padding is not purely periodic and that `encode_slp_description` is self-contained (corrected lemmas recorded); Rule-110 H1/H110-ring remains conjectural; B3’s block-CA encoding/no-go is unconditional but is a relabeling of q-ary rules, not a fixed single-cell binary radius-one theorem.
5. **X1 matrix:** `6 pass`-class rows before follow-up; refreshed 50-row matrix has 12 pass, 4 conditional, 4 model-dependent, 28 refute, 2 unverified. The matrix is retained as a red-team record, not as a substitute for the selected certificate.

## 9. Other Round-8 lane outcomes (not selected as the frontier theorem)

- **A2 algorithms:** exact automatic-sequence/offset-residue algorithms and counterexample families for additive/affine ECA; canonical/periodic/bounded-support special cases remain polynomial; confirms the hardness instance does not contradict these restricted regimes.
- **A4 boundary audit:** separates ring/line/open, fixes fixed-zero open-boundary behavior, gives explicit boundary witnesses; the selected A3 reduction uses interior cones where all agree.
- **B1/B2/B3/B4 (target B):** H1/H110-ring remains conditional/conjectural; block-CA q-ary transfer and no-go theorems are proved; no fixed binary radius-one Rule-110 binary-T theorem is obtained. Target B is **not** selected as resolved.
- **C1/C2/C3/C4 (target C):** scoped clock-free partial-observation/feedback theory, finite model audit, and 62-theorem Lean core; C4 qualifiers prevent an unqualified universal realization/interface-testing claim. Target C is **not** selected as a universal theorem; the Lean core is retained as proved supporting theory.
- **X2–X5:** deterministic goal queue/certificate predicate, held-out benchmark, model bridge, and certificate registry/checker; X2 validates the selected certificate; X5 registry is bounded and hash-bound.
- **S1 source audit:** primary-source ledger and novelty verdict (`partially_novel` for target A).

## 10. Next decisive experiment

1. **Rule 150 / Rule 105:** either find an SLP aggregation algorithm exploiting its symmetric period-3 mask, or construct a different parity-hardness reduction matched to trinomial supports; the current subcube mask reduction does not transfer.
2. **Unconditional/structural lower bound:** investigate whether arbitrary two-SLP GF(2) inner product with an `O(log N)`-mask SLP admits a polynomial algorithm; A1/A3 show such an algorithm would put parity-CNF in `P`, so this is now a sharply isolated open problem.
3. **Fixed binary radius-one Rule 110:** materialize an explicit H1/H110-ring lift (or a concrete fixed non-linear rule) with the same adversarial/source discipline; B3’s q-ary block encoding is not enough for target B’s strongest reading.
4. **Target C:** formalize the six C1/C4 qualifiers and search for a universal substitutivity semantics or a counterexample; current Lean core is a finite-context profile theorem, not a universal interface realization theorem.

**Bottom line:** the frontier goal has a complete, independently replicated, source-audited **conditional lower-bound certificate for target (a)**; it is not an unconditional lower bound and does not claim resolution of targets (b) or (c). The certificate is bound to exact hashes, tests, claims, adversarial results, source audit and command records, and the next scientific work is Rule 150/105 and unconditional/structural questions.
