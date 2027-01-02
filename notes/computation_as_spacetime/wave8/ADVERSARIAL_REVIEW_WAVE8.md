# Wave-8 Adversarial Review (independent verification pass)

*Reviewer: independent adversarial reviewer. Scope read: `DIRECTION.md`, `WAVE8_BRIEF.md`, all `notes/computation_as_spacetime/wave8/*.md` (W8-A through W8-K, orchestration log), and the relevant Wave-8 labs under `experiments/computation_as_spacetime/wave8/`, plus the W8-I Lean core / integration files. Only this file was created; no research/lab source, prior note, lab result, or Lean source was modified; no commit; no staged files.*

**Verdict.** Wave 8 is substantively careful about physical/geometry overclaim (no Lorentzian/curvature/dimension/agency/QG claims found) and most finite labs reproduce exactly. However, there are **five concrete mathematical/definition errors** (W8-A, W8-B, W8-C, W8-G), several **overstatements/proof gaps** (W8-A Prop. 1.2, W8-C planarity sub-proof, W8-D Theorem 6(2)), one **disclosed post-eval protocol deviation** (W8-H), and one **stale comparison** (W8-K §5.6). None overturns the major negative/boundary conclusions, but corrections are required before Draft 0.8 or citation.

---

## 1. Ranked findings — actual errors (must fix)

### E1 (High; W8-A): `Dep_ρ = ∅` for coordinate-injective presentations is false for multi-block damage families

**Location.** W8-A Definition 2.4 / D3, Lemma 2.6(b), and the summary table's claim that replica/coordinate-injective presentations have `Dep_ρ = ∅` for every deterministic type-restoring `ρ`.

Lemma 2.6(b) asserts: if every single-block projection `π_i: W → Q` is injective, then `Dep_ρ(i) = ∅` for every `i` and every deterministic type-restoring `ρ`. Its proof says that when `D ∪ {j} = S` (all other blocks erased), `i∈D`, `j∉D` forces `|S| ≤ 2`. That inference is false: a damage family `𝔇 ⊆ P(S)` may contain `D = S \ {j}` of size `|S|−1`; `|D|=1` was silently assumed.

**Counterexample.** `S={0,1,2}`, `Q={0,1}`, `W={(0,0,0),(1,1,1)}` (three-replica code; every `π_i` injective, `obs` injective), damage family `𝔇` containing `{0,1}` (e.g. all sets with at most two blocks erased), and `ρ` the unique replica completion. For `i=0, j=2, D={0,1}`: the two survivors (`block 2 = 0` vs `1`) agree outside `D ∪ {j}=S` vacuously, and `ρ(u)|_0` differs (`0` vs `1`), so `2 ∈ Dep_ρ(0)`. In fact `Dep_ρ(i)` contains the one surviving block for each two-block erasure, giving `Dep ≠ ∅` for this coordinate-injective code. Even with only single-block erasures plus `∅`, Lemma 2.6(b) is true for `|S|≥3`; the error is the unrestricted `𝔇` wording.

**Fix.** Add the hypothesis that `𝔇` consists only of single-block erasures (or state `Dep_ρ = ∅` only for `D` with `|D| ≤ 1` and `|S| ≥ 3`). The parity-vs-replica comparison of Lemma 2.7 and Theorem 3.1 use `𝔇 = {∅,{0},{1},{2}}`, so they are unaffected; the general D3/D4 claim is not.

### E2 (High; W8-A): `≼_impl` order is reversed in Theorem 4.2 / Corollary 4.3

**Location.** Definition 2.2, Theorem 4.2, Corollary 4.3.

Definition 2.2 fixes `b ≼_impl b'` iff a protocol for `b'` uses finitely many black boxes solving `b`, and explicitly calls this "b at least as strong as b'". Hence if the stage-`n+1` protocol uses `b_n`-boxes, the definition gives `b_n ≼_impl b_{n+1}` (i.e. `b_n` is at least as strong as `b_{n+1}`). The note then writes
`b_0 \succeq_{\mathrm{impl}} b_1 \succeq_{\mathrm{impl}} b_2 \succeq \cdots`
which is the opposite of what the definition entails; transitivity of `≼_impl` gives `b_0 ≼ b_1 ≼ b_2 ⋯`. Likewise "a strict upward step `b_n ≺_impl b_{n+1}` (`b_{n+1}` strictly stronger than `b_n`)" is reversed: under Definition 2.2, `b_n ≺ b_{n+1}` means `b_n` is strictly stronger. Corollary 4.3's claim "every `b ∈ ℳ(b_0)` satisfies `b ≼_impl b_0`" is also reversed: a task solvable from `b_0` boxes gives `b_0 ≼_impl b` (so `b` is at most as strong as `b_0`).

**Impact.** The conceptual conclusion ("single-oracle chains cannot increase implementation power; strict power increase needs a new primitive") is correct, but the displayed theorems/inequalities and the parenthetical identification of strictness are false as written. The lab does not test `≼_impl`; it only tests `≼_ref`. **Fix.** Flip the `≼_impl`/`≽_impl` symbols in Theorem 4.2 and Corollary 4.3 and rewrite "strict upward step" as `b_{n+1} ≺_impl b_n` (or define `≼_impl` in the opposite direction consistently throughout).

### E3 (Medium; W8-B): D1's global injective branch-label requirement contradicts the advertised `E1` table

**Location.** W8-B D1(1) vs §4 `E1` table and `results.json`.

D1(1) says the branch rules carry "an injective labelling `lab: ℬ → Λ` into a finite label set Λ ... and `lab` is injective on the branch rules applicable at any fixed branch phase." If `lab` is globally injective, the second clause is redundant. `E1` explicitly has B1 (`Q0 → 1 Q0d`, label `1`) and B3 (`Q1 → 1 Q1d`, label `1`), and the lab's own checks report `branch_labels_unique_global: false`, `branch_labels_unique_per_phase: true`. Thus `E1` violates the literal D1 definition and is not a BDPT ULRF as stated.

**Impact.** No effect on the branch-language computation or the non-regularity proof: a current branch phase plus the label determines the rule, so D2's "unique rule labelled λ" still holds per phase. **Fix.** Delete the global-injectivity claim and state the intended per-phase injectivity (or define `lab` as `(phase, appended symbol)` so it is globally injective). Also clarify that `E1`'s 13-symbol alphabet treats `Q0i`, `Q0d`, etc. as single tokens, not substrings of `Q0`; the lab's `matches` is token-based and correct.

### E4 (Medium; W8-C): Displayed coordinator `C_n` realizer does not realize `C_n`

**Location.** W8-C Theorem 4.3(2) (around line 221).

The note states that for the coordinator `C_n` (all `a_i < b_j`, including diagonal, no within-block comparabilities), the two linear orders
`a_1<…<a_n<b_1<…<b_n` and `b_n<…<b_1<a_n<…<a_1`
"intersect to give all cross relations." The second order puts every `b_j` before every `a_i`, so its intersection with the first order contains **no** `a_i < b_j`; it realizes the reverse order, not `C_n`. The correct pair is
`a_1<…<a_n<b_1<…<b_n` and `a_n<…<a_1<b_n<…<b_1`
(all `a` before all `b`, reversing within each block), which is what the lab's `coordinator_realizer` actually constructs (`w8c_task_geometry.py` lines 733–736), and which is verified for `n=2,3,4`.

**Impact.** The conclusion `dim_OM(C_n)=2` and the boundary/non-forcing witness are correct (lab is correct); only the written proof's displayed realizer is wrong. **Fix.** Correct the displayed order in the note.

### E5 (Medium; W8-G): "12 of 16 residue classes" for `r_2(5,f)` contradicts Theorem 2.6/ledger

**Location.** Orientation item 2 (line 13), "What counts as advance" (line 14), §2.3 heading (line 125), Corollary 2.8 (line 177), vs Theorem 2.6 and ledger table line 319.

Theorem 2.6 gives exact all-`f` formulas for `f mod 16 ∈ {6,…,15}` — **10** residue classes — plus exact **isolated small values** `f=0,1,2,3,4,5` at `q=0` (the formula `f=16q+r` has `q=0` only). The remaining residues `0,…,5` have width-1/2 brackets for `q≥1` (Table 2.9). The ledger correctly says "exact small `f≤5` and 10 residue classes `f mod16=6..15`." Therefore claims of "12 of 16 residue classes" exact all-`f` and "attained on 12 of 16 residues" are incorrect/internally inconsistent. **Fix.** State 10 of 16 all-`f` residue classes, plus six exact small-`f` values at `q=0`; if any two additional residue classes are intended, the construction is missing and must be supplied.

---

## 2. Proof gaps / overstatements requiring correction or explicit hypothesis

### G1 (Medium; W8-A): Proposition 1.2's `Const_1^{sep}` "at every stage of `J(X)`" needs nondegeneracy; recursive `J` construction and `K`-preservation are under-specified

- **Degeneracy.** `Const_1^{sep}` is coordinate-separability on the *realized* stage transition set. If a staged datum has only one realized `(τ_n, θ_n)` at a stage (e.g. a single-branch deterministic `T`), every coordinate is constant and hence both old- and fresh-determined; `Const_1^{sep}` fails despite adding `h`. The proof of (6) assumes (a) both `θ` values occur for a fixed `τ` and (b) parity varies across realized `τ` for a fixed `θ`. These must be stated (e.g. rich branch tree at every stage). For `H(T)` with a positive-rate/ML-random complement tree this is plausible, but it is not proved for arbitrary `X` as claimed.
- **Recursive type definition.** `σ_{n+1} := (τ_{n+1}, θ_n, h(τ_n,θ_n))` with restriction "dropping the new block `(θ_n,h_n)` and restricting `τ_{n+1}` to `τ_n` (the older h-blocks are kept)" is not a well-defined recursive definition: if `τ_{n+1}` is the parent type it does not contain older `h`-blocks; if it is a padded type, the restriction must drop the right new coordinates and the construction must be written inductively (e.g. `σ_{n+1} = (σ_n, τ_{n+1}, θ_n, h(τ_n,θ_n))` with `res^J_n` dropping the new block).
- **Kolmogorov preservation.** For general `X`, `K_{e_J}(T^J_n) = K_e(T^X_n)+O(1)` holds only if every `θ_n` is computable from `τ_{n+1}` (as in canonical prefix tables). Otherwise padding `θ_n` at every stage adds up to `Θ(n)` bits, not `O(1)`. The canonical `H(T)`/`F_B` case has this property; the universal statement for "every staged datum X with computable Φ" does not.
- The lab Part D only checks a single-step full cross product `X×Θ` (`|X|=4, |Θ|=2`), not recursive stagewise `Pers`/restriction or `K` preservation. It cannot certify the general proposition.

**Fix.** State the nondegeneracy, canonical-table/θ-recoverability, and recursive construction explicitly; or restrict Prop. 1.2 to the canonical prefix-table witnesses where they hold. The no-go *message* (trace-level `Const_1` is not robust under computable recoding) survives.

### G2 (Medium; W8-C): planarity non-forcing proof's "triangle blow-up large enough" is not available for fixed prism/K3,3

**Location.** §2.2 (H) planarity paragraph.

The proof starts from prism and `K3,3` (`N_base=6`) and claims one can choose "the triangle blow-up large enough that `3N_base ≥ m`". Blowing up each vertex to a triangle gives exactly `3N_base = 18` vertices; for Hanf threshold `m > 18` from Libkin Theorem 4.24 this cannot be enlarged without changing the base pair. The argument is repairable: threshold equivalence only requires for each `d`-type that the two counts are equal and either both `< m` or both `≥ m`; equal counts below `m` also suffice. So the conclusion is fine, but the stated choice is invalid as written. **Fix.** Drop the `3N_base ≥ m` requirement (equality of counts suffices), or choose a larger same-`(N_base,E_base)` planar/nonplanar cubic pair. Also correct the overbroad phrase "start from two cubic graphs with same N and E" after subdivision (the subdivided graph has degree-2 vertices, though max degree ≤3 is what Hanf needs).

### G3 (Medium; W8-D): Theorem 6(2)'s "no Čech-cohomology invariant ... is complete" is broader than the cited primary evidence

**Location.** §0 item 3, §1 "What is impossible", Theorem 6(2) heading and consequence, vs §8 residual risk 2.

The cited primary results (verified in this review: Abramsky–Mansfield–Barbosa abstract/sufficiency; Carù arXiv:1701.00656v1 Prop. 3.1/Theorem 3.2/§4 `SC∧¬CLC` counterexample/Prop. 5.6) establish that the **standard Čech obstruction hierarchy of the support presheaf** (`H^1` and the higher `2q+1` relative obstructions, with `F_Z`/coefficient presheaves as developed in that literature) is not complete for strong contextuality, and that higher levels vanish on no-signalling models. They do not rule out every conceivable cohomology theory/invariant built from the support presheaf. The note's own §8 qualifies this, but the theorem/finding wording does not. **Fix.** Replace "no Čech-cohomology invariant of the support presheaf is complete" with "the standard Čech obstruction theory (AMB/Carù) is not complete"; keep the exact support-presheaf no-go of Theorem 6(1) (CHSH same-support pair), which is genuinely stronger and correct.

**Verified primary evidence for W8-D/W8-B:** Carù (`arXiv:1701.00656v1`, QPL 2016 EPTCS 236 pp. 21–39) p. 28 §4 explicit `SC ∧ ¬CLC` model on a `(2,2,4)` Bell scenario disproving Conjecture 4.1 (Conj. 8.1 of AMB); p. 30 Prop. 5.6 "No-signalling empirical models are cohomologically q-non-contextual for any q≥0" (with Prop. 5.5 hierarchy `CLC^{q+1} ⇒ CLC^q`). Guha–Jecker–Lehtinen–Zimmermann, "Parikh Automata over Infinite Words", FSTTCS 2022, LIPIcs 250 40:1–40:20, p. 40:11 states verbatim: "Every nonempty ω-regular and every nonempty ω-context-free language contains an ultimately periodic word, which is a simple consequence of them being of the form ⋃_j L_j(L'_j)^ω." This supports W8-B Theorem 3.2/Cor 3.4 (Cohen–Gold characterization as read through Thomas and the survey, not the 1977 paper directly).

### G4 (Medium; W8-H): post-eval verifier changed from the preregistered hash

**Location.** W8-H `PREREGISTRATION.md` line 67 records `independent_verify.py` SHA-256 `362d53a1…`; actual current file SHA-256 is `7d6f539b34a87883843528a9db722167f3b2f92a0eaaba977f98c6d457ce8712`; `run_eval/verification.json` was regenerated after the official run and is the only official artifact produced by the non-preregistered verifier.

The note/README disclose this and say only two verifier-only bugs were fixed (relative path probe target; truthiness of non-empty status strings), with no official public/truth/predictions/evaluation/blinding file modified. I reran `audit_blinding.py --run-dir run_eval` (`ok=true`), `independent_verify.py run_eval` (`43 checks, failures=[], metric_mismatches=[], ok=true`) and `pytest` (`5 passed`); the report numbers in the note match `evaluation/evaluation.json` (`47` checks, `1` failed `h5_motif2_PR_ba_ge_0.80`, 46/47 pass; counts 192/48, primary 144; P/R continuity 48/48 vs 0/48). So the result is not in doubt, but the **protocol** had a preregistered verifier replaced after seeing eval outcomes. **Fix/record.** Archive the old/new verifier diff and the reason, and in the synthesis mark `verification.json` as post-hoc verification rather than the preregistered verifier artifact. Also note the proof/verification independence limit already disclosed (generator replay reuses `generator.py`).

### G5 (Low/Medium; W8-K): stale W8-A comparison and ambiguous latent-spectator example

- §5.6 explicitly says "No W8-A note existed when this comparison was written (only W8-I and this lane under wave8/)." Timestamps confirm W8-K (06:17) predates W8-A (06:27). Thus §§5.4/5.6's four constraints are pre-W8-A predictions, not a comparison to W8-A's actual `Dep_ρ`/`OG_1^{dep}`/Theorem 3.5. The synthesis must not cite W8-K as evaluating W8-A; update §5.6 or label it stale.
- Theorem 4(4) says a latent spectator `({z},{z→z})` "adds only organizations supported on seeds containing z (e.g. `{z}` and `{a,z}`)" without stating the base. `{a,z}` is an organization only if the base already has `{a}` as an organization (as in the lab's `F1=(a→a,a→∅)`); for the base `F0=(a→∅)` no organization, `{a,z}` is not self-producing. The lab uses `F1`, so the check is right; the theorem sentence needs the base qualifier.
- No mathematical error found in W8-K Theorems 1–5: the closure/self-production/production results, finite cycle necessity and infinite acyclic counterexample, absorption theorem, spectator decomposition, and the 4096-subset counts (`1606` behaviors, `58` minimal bases, size distribution `6/36/16`) all check out. The n=4 minimal bases `R4` vs `R2+3` are genuinely inclusion-minimal, different sizes and non-isomorphic.

### G6 (Low; W8-A): Prop. 1.1's `G` may use restriction maps not in the declared constructor operation set

Proposition 1.1(2) rewrites `F(τ(A_{i_1}),…,τ(A_{i_k}),θ_n)` as `G(τ(A_n),θ_n) := F(res_{i_1,n}(τ(A_n)),…,res_{i_k,n}(τ(A_n)),θ_n)` and says "with the same declared operations". If the restriction maps `res_{i,n}` are only part of the encoding and not operations the constructor may call, `G` lies outside the declared constructor syntax; the collapse is extensional, not syntactic. The conclusion "no predicate on type values alone can distinguish" is still valid, but the "same declared operations" phrase should be qualified (allow res maps as declared computable operations, or speak of extensional functions).

### G7 (Low; W8-G): Theorem 5.2's local-support projection wording has an off-by-one in prose

In the proof of `dim π_{v∪N_A(v)}(C) ≤ d_A(v)+1−f`, "Every vector in W_1 ... local-support says its weight is ≥f" means the **neighbour pattern** weight (after dropping the `v`-coordinate) is ≥f; the full projected vector weight is ≥f+1. The final inequality is correct. Clarify for readers. I found no error in Theorem 5.2's Shearer/dual-support bounds or in the arithmetic of Theorems 2.4–2.7/4.1/4.4/5.1.

---

## 3. Ranked limitations / honest-scope items (not errors)

1. **W8-A:** the `Const_1` no-go is explicitly encoding-relative; the `J`-padding is a computable recoding, not an impossibility for every conceivable trace predicate. `Dep_ρ` is bolt-on-able (Thm 3.5) and is a repair-channel analogue, not biological closure; `≼_ref` is only one-round finite; `HKR` 2011 draft page numbers differ from the 2013 book (inherited via W7-J).
2. **W8-B:** positive ULRF table (`O-W7A-1`) remains open; `E1` is a negative boundary table (all branches computable), not positive-rate evidence; BDPT/phase-termination/graded-chain `Ch^gr` are required hypotheses; `Ch` literal unrestricted reading degenerates (`GA/NGA` trivial) — this is an important semantic correction that must be propagated to synthesis.
3. **W8-C:** classification is limited to declared six-stratum `ℒ_T`; graph-metric divergence is presentation-relative and static/single-layer; all finite witnesses `N≤28`; Hanf/threshold/expander existence are standard asymptotic assumptions; Gaifman/Dushnik–Miller originals not fetched; planarity certificates finite (46,656 rotations). No universal task-language claim is made.
4. **W8-D:** no common cohomology/homology, no latent-space identification, no T14 O2 closure, ALT-E remains absent; `P_R`/`Sep` is object-level and standard ingredients; CNS no-go is only for proper-reduction-factorable invariants in the declared two-lab finite-dimensional class; OCB `≤3/4` bound and allowed-term validity are cited primary, not reproved; CHSH pair is exact but finite scenario; Theorem 6(2) scope must be softened (G3).
5. **W8-E:** general finite-PES least-base classification remains open; `n≤6` census bounded; graph-PES ACFs identified with triangle-free connected coverings, not B-V fibrations generally (B-V "proper/prime" terminology clashes are noted); infinite family is graph-PES constant-label, not flow/asymmetric; B-V `Theorem 4.3` covering non-uniqueness noted as prior art (Leighton secondary via B-V).
6. **W8-F:** `R=3` exact optima exhaustive for one spec; `k≥3` only unrestricted; lossless `k≥3` open; no improvement of `(3/14)R`/`(3/7)R`; cost coefficients compare certified witness pairs, not global minima; external literature only abstract-level; `A=1` zero-premium not proved for all `R` (orbit-short lemma only).
7. **W8-G:** finite `r_2(n,4)`/`r_2(n,6)` intervals remain open; database records not re-proved; `r_2(23,4)=10` exact rests on Hamming lower + linear `[33,23,5]` record; `f=o(n)` constant `[1/2,1]` and `f=Θ(n)` open; count-blind classification is block-separated carriers; bridge R1/C2 and bounded-degree linear 1-SLR only; general nonlinear bounded-degree 1-SLR open; Gács 1D boundary retained; no all-parameter claim from finite rows.
8. **W8-H:** finite synthetic classes matched by construction; 192 fabrics from 48 source skeletons (not i.i.d.); `S`/`I` mixed continuity truth; isolation is local cooperative code hygiene only (no OS namespaces); timestamps local; generator replay reuses `generator.py`; honest miss preserved (`h5_motif2_PR_ba_ge_0.80` fails 0.7917); verifier post-eval hash change (G4).
9. **W8-I:** 22 modules / 2027 constants / 1189 theorems / 932 probes all verified by rerun; full-mask constant-output two-component specialization; no conversion theorem to older `OperationalFactorization.DetMaskSpec` or Python lab; W7-G/F/A targets unformalized; counts are audit evidence, not conceptual progress. Note file docstring in `Wave8Formal.lean` says "Wave-7 finite core" although it is the Wave-8 module; harmless label.
10. **W8-J:** finite N=16 carriers and 6-event posets; asymptotic claims limited to elementary `P_n,C_n,K_n,S_n` and path stamps; internal observer is a declared rooted view, not learning/adaptation; `A1–A7` axioms are a checklist for physical lift, not derived; no universal response or curvature theorem; no relation to W8-A constructional dependence. I found no mathematical errors in J1–J6 or the lab table.
11. **W8-K:** CPF is monotone fixed-type set closure, not Dittrich general stoichiometric flux; no multiset consumption/conflict/rates; intervention semantics chosen; bounded scans `n=2`/`n=4`; no infinite/machine-checked claims; no claim of completing the program; no novelty claim; stale W8-A comparison (G5).

---

## 4. Verification commands run (all in `/home/erikg/causal-fabric`)

All commands were run with bounded timeouts; no source/result file was edited by this review. Producer runs may rewrite `results.json` in place; every reproduced hash matched the lane note exactly.

| Lane | Command(s) | Result |
|---|---|---|
| W8-A | `python3 w8a_lab.py /tmp/w8a_results_check.json`; `python3 -m unittest discover -s tests -q`; `sha256sum results.json` | `checks: 50/50`; `7 tests OK`; both file hashes `019a7b5a…f7bb` |
| W8-B | `python3 -m unittest discover -s tests -q`; `sha256sum tables/E1_ulrf.json results.json`; inspected `results.json` | `7 tests OK`; table `7137b79d…cf1c7`; results `00d7da68…3c95`; `branch_labels_unique_global=false` exposed E3 |
| W8-C | `python3 w8c_task_geometry.py`; `python3 -m unittest discover -s tests -q`; `sha256sum results.json` | exit 0; `11 tests OK`; `0c24f97e…af1d` matches note |
| W8-D | `python3 experiment.py`; `python3 check.py`; `python3 -m unittest discover -s tests -q`; `sha256sum results.json` | `CHECK OK`; `13 tests OK`; `984c2ad0…1bcd` matches note; CHSH/OCB exact outputs checked |
| W8-E | `timeout 180 python3 minimum_base_w8.py`; `python3 check_results.py`; `python3 -m unittest -q test_minimum_base_w8.py`; `sha256sum results.json` | `ALL W8-E CHECKS PASSED`; `11 tests OK`; `fc8a2670…42c9` matches note |
| W8-F | `timeout 120 python3 experiment.py`; `timeout 120 python3 independent_check.py`; `pytest -q tests/ -p no:cacheprovider`; `sha256sum results.json` | canonical `{"all_checks_ok":true,"sha256":"19cb10e6…fd81","bytes":8948}`; independent `57 checks, 0 failures`; `5 passed`; file hash `8786e417…3332` matches note's file-hash explanation |
| W8-G | `timeout 180 python3 w8g_coding_hardening.py`; `timeout 180 python3 independent_check.py`; `python3 -m unittest discover -s tests -q`; `sha256sum results.json` | producer `1021` checks all pass; independent `377 checks, 0 failures`; `11 tests OK`; `343f35f9…aa11` matches note |
| W8-H | `python3 audit_blinding.py --run-dir run_eval`; `python3 independent_verify.py run_eval`; `pytest -q tests/ -p no:cacheprovider`; `sha256sum PREREGISTRATION.md frozen_calibration.json run_eval/*.json independent_verify.py` | blinding `ok=true` all 10 checks; verifier `43 checks, 0 failures, ok=true`; `5 passed`; prereg `e8c1e309…d418`; calibration `012d4fc8…a79f`; verification `824276c3…a286e0`; current verifier `7d6f539b…ce8712` = post-eval hash (G4) |
| W8-I | `timeout 300 python3 proofs/lean/CausalFabric/verify_causal_fabric_lean.py --json-out /tmp/review_cf_verify.json` (background `nohup`, completed ~2 min) | `PASS`, exit 0; `22/22` modules compile; `2027` audited constants; `1189` theorem constants; `932/932` axiom probes; `0` violations/failures; report `/tmp/review_cf_verify.json` SHA-256 `9ff76ca8…ea3` (regenerated timestamp differs from claimed snapshot `bc65048d…039a`, counts identical) |
| W8-J | `PYTHONDONTWRITEBYTECODE=1 python3 w8j_lab.py`; `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p 'test_*.py' -q`; `sha256sum results.json` | `25/25` checks; `11 tests OK`; `aa782667…695f` matches note |
| W8-K | `python3 cpf_lab.py`; `python3 check_cpf.py`; `sha256sum results.json` | `ALL CHECKS PASSED (140 independent checks)`; `n2`/`x4` recomputations match; `166eb592…955` matches note |

**Git:** `git diff --cached --name-only` empty throughout; `git status --short` shows only untracked `notes/.../wave8/`, `experiments/.../wave8/`, `proofs/lean/CausalFabric/Wave8Formal.lean`, and the three W8-I-authorized modified Lean doc/integration files (`CORRESPONDENCE.md`, `Integration.lean`, `README.md`). No prior-wave research note or manuscript was modified.

**External primary checks performed in this review:** Guha–Jecker–Lehtinen–Zimmermann, *Parikh Automata over Infinite Words*, FSTTCS 2022, LIPIcs 250, p. 40:11 (fetched PDF, statement on nonempty ω-context-free ⇒ ultimately periodic); Carù, *On the Cohomology of Contextuality*, EPTCS 236 (2017) pp. 21–39, arXiv:1701.00656v1 (fetched PDF: §4 `SC∧¬CLC` counterexample p.28; Prop. 5.5 p.30; Prop. 5.6 p.30 no-signalling models q-non-contextual for all q≥0). These corroborate W8-B's ω-CFL boundary and W8-D's standard-Čech incompleteness, with scope qualification G3.

---

## 5. Recommendations before Draft 0.8 / citation

1. Fix the five actual errors: E1 (W8-A Lemma 2.6(b) single-erasure hypothesis/counterexample), E2 (W8-A `≼_impl` orientation), E3 (W8-B D1 label injectivity), E4 (W8-C coordinator realizer), E5 (W8-G 10 vs 12 residue classes).
2. Tighten W8-A Prop. 1.2 (nondegeneracy, recursive `J`, θ-recoverability/K preservation) and W8-A Prop. 1.1 ("same declared operations" qualification).
3. Fix W8-C's planarity sub-proof (drop `3N_base≥m` requirement) and W8-D Theorem 6(2) wording to the standard AMB/Carù Čech hierarchy.
4. Record W8-H's verifier hash deviation and diff; label `verification.json` post-hoc; preserve the honest miss.
5. Mark W8-K §5.6 stale relative to the actual W8-A note and add the base qualifier to the latent-spectator example; do not cite W8-K as a comparison to W8-A.
6. Propagate W8-B's `Ch^gr` chain-selection correction to the synthesis; preserve the open status of the positive ULRF table (`O-W7A-1`), finite `r_2` intervals, general finite-PES uniqueness, and ALT-E absence.
7. No change needed to the physical/novelty disclaimers: I found no unsupported curvature, Lorentzian, dimension, quantum-gravity, agency, selection, or novelty claim.

**Residual risk of this review.** Timeboxed independent pass; I read the notes and key labs/tests, executed all available lab checks and the full Lean verifier, and fetched two external primary sources but did not re-derive every cited external theorem (e.g., Libkin Hanf, Boldi–Vigna, OCB/CHSH, Brouwer/codetables records) from their original PDFs. The five errors above are independently verified by direct inspection or counterexample; remaining overclaim/proof-gap items are identified with their exact locations for correction.
