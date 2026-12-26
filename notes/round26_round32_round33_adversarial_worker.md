I have completed the audit within the available tools (read-only inspection; no shell/write tool was available in this session, so the artifact is returned here for the runtime to persist to `notes/round26_round32_round33_adversarial_worker.md`).

---

# Round-33 Adversarial Worker Audit (commit `e8aee8d`, lane `experiments/round26_round32/round33`)

Scope audited: `core.py`, `verifier.py`, `lab.py`, `worker_harness.py`, `claims.tsv`, `notes/round26_round32_round33_manuscript.md`, `proofs/lean_mathlib/round26_metadata/Round32/Round33/CausalProjectionLoss.lean`, plus `data/results.json`, `manifest.json`, `notes/round26_round32_round33_{STATUS,report,workers,audit,theorem_map}.*`, `sources/round26/round32/round33/source_validation.json`, `tools/check_round26_round32.py`, `experiments/round26_round28/core.py`, `experiments/round26_round29/core.py`, `experiments/round26_round30/{verifier,core}.py`, `experiments/round26_round32/counterexample.py`.

**Verification limitation (stated up front):** this session had only read/grep/find/ls tools — no shell. I therefore did **not** execute the checkers, worker harness, standalone projection verifier, or `lake env lean`; all findings below are from source inspection and hand recomputation. Commands the supervisor must run are listed at the end. I did verify the relevant Mathlib lemma names exist in the local checkout (see Correct).

---

## Review

### Correct (verified by inspection / hand recomputation)

1. **Semantics of `E_q`, `boxClosure`, `rClosure`** — `core.py:27-43` computes `box_closure(E,sizes)` = product of coordinate projections of `E` and `r_closure(E,sizes,r)` = all tuples whose every `r`-subset projection occurs in `E`. This matches `boxClosure`/`rClosure` in `CausalProjectionLoss.lean:27-95` (`∀ i, ∃ t ∈ E, t i = s i` and `∀ I, I.card = r → ∃ t ∈ E, ∀ i ∈ I, t i = s i`) and the manuscript §1–2 definitions. `r=k` gives `J_k = E` in both languages.
2. **Round-32 fiber diagnosis** — `results.json` certificate fibers reproduce `RHO = ((0,3,4),(2,5,5),(1,5,6))` exactly: `E_5={(1,1),(1,2),(2,1)}`, all six other fibers singletons; box adds `(2,2)`; loss 1; corner `(2,1)/(1,2)`; minimal star size 2 (hand-checked against `minimal_star_size`, `core.py:46-60`). Manuscript §3's "marginal intersection `{5,6}` ⊋ residual `{6}` at pair `(2,2)`" checks out: `X_0(2)={1,5,6}`, `X_1(2)={4,5,6}`.
3. **Exhaustive counts are arithmetically self-consistent, not just re-asserted** — I recomputed independently: boxes on `(2,2)/(2,3)/(3,3)` = `1+3·3=10`, `1+3·7=22`, `1+7·7=50` (matches 16/64/512 relations, 592 total). For k=3 the reported `r1_loss_total=720` and `r2_loss_total=128` reproduce analytically: `Σ_E|J_1|=8·(256−48+12−2)=1744`, `Σ_E|J_2|=8·(256−192+96−16)=1152`, `Σ_E|E|=1024` ⇒ 720 and 128. `r1_decomp=28=1+(2²−1)³`.
4. **Parity family numbers** — even-parity extension argument is valid for all `r<k` (a remaining coordinate exists), so `J_r = 2^k`, loss `2^(k-1)`; rows 2,4,8,16,32 in `results.json` match the truth table I re-derived.
5. **Diagonal family** — `diagonal_network(m)` (`core.py:249-258`) is a legitimate verified `R=1` realization (`E_0={(i,i)}`, box `m²`, loss `m²−m`), and the **nonminimal-scope caveat is stated in the claim itself** (R33LOSS-07), in `core.diagonal_family_check`'s `note`, and in manuscript §4. Scope discipline here is correct; Lean `diag2_loss_count` (`lean:311`) matches the formula including `m=0`.
6. **Lean statement fidelity (not compile-verified)** — `k2_box_iff_no_corner` (`lean:171`), `rClosure_antitone`/`rClosure_full_eq`, `lossless_box_iff`, `projection_loss_witness_iff`, `constant_fiber_lossless` state exactly what the manuscript attributes to them; the `theorem_map.tsv` row for `parity_general_not_lossless` ("every k>=2 even-parity fiber is not box-lossless") is honest about the level-1 content. Mathlib names used (`Finset.exists_superset_card_eq` in `.lake/packages/mathlib/Mathlib/Data/Fintype/Card.lean:372`, `Finset.eq_univ_of_forall` in `Data/Fintype/Defs.lean:107`, `Finset.card_image_of_injective` in `Data/Finset/Card.lean:262`) exist with the used signatures. No `sorry`/`admit`/`native_decide`/`unsafe`/`axiom` tokens in the source (the `#print axioms` lines do not match the checker's `\baxiom\b` regex). Theorem declaration count = 19, matching `manifest.theorem_count` and the checker's expected 19.
7. **Sources/novelty** — `source_validation.json` has 9 records and 6 novelty rows, matching the citations in manuscript §5 (Aho-Beeri-Ullman 1979, Fagin 1977, Beeri-Fagin-Howard 1977, Rissanen 1977, Abramsky-Brandenburger 2011, Kolda-Bader 2009, Miettinen 2011, Metzler-Miettinen 2015, Pearl 2009). Bibliographic metadata (venues/pages/DOIs) is consistent with my own knowledge; verification is labelled "metadata-level", which is honest. Claim R33LOSS-08 is `qualified`, not `proved`, and disclaims priority. The two mathematical correspondences asserted are correct: (i) level-1 closure = natural join of `π_{Q,S_i}(E)` (proof: `(q,s_1..s_k) ∈ ⋈_i π_{Q,S_i}(E) ⟺ s_i ∈ π_i(E_q)`); (ii) non-box indicator tensor has Boolean/nonnegative rank ≥ 2. `(7,7)` vs `(3,3)` = 4 extra states/component is correct arithmetic on the certified instance.
8. **Preservation guard is real code, not just prose** — `check_round26_round33.py` enforces `git diff --name-status 71fc314` plus untracked files only under `experiments/round26_round32/round33/`, `notes/round26_round32_round33_`, `proofs/.../Round32/Round33/`, `sources/round26/round32/round33/`, and byte-compares root `claims.tsv` against `71fc314:claims.tsv`. All four Round-33 prefixes are also inside Round-32's own `ALLOWED` tuple (`tools/check_round26_round32.py:7-11`), so the nested lane does not trip the preserved Round-32 checker. (This file-only adversarial report matches `notes/round26_round32_round33_`, so it will not break that guard.)

---

### Finding: P1 — R33LOSS-06 / manuscript §4 "Theorem 4" replicated-residual realization is stated for *any* finite availability spec, but the construction is only valid when every action's participant set is the full component set

- **Location:** `experiments/round26_round32/round33/core.py:223-247` (`replicated_network`), `core.py:279-302` (`memory_examples`), `experiments/round26_round32/round33/claims.tsv` R33LOSS-06 ("for any finite availability spec Q with R residuals … realizes Q at profile (R,...,R), has singleton fibers E_q={(q,...,q)}"), `notes/round26_round32_round33_manuscript.md` §4 Theorem 4, `notes/round26_round32_round33_report.md` ("replicated residual realization (R,...,R) is **always** network-verified and lossless"), `results.json` memory `note` ("always realizes Q").
- **Evidence (counterexample inside the repo's own API).** Take
  `S = spec_from_model(2, 2, 0, [[1,1],[1,1]], [((0,0),3), ((0,0),0)])`, `RS = from_availability_spec(2, (frozenset({0}), frozenset({1})), S)`.
  `from_availability_spec` (`experiments/round26_round29/core.py:27-42`) accepts arbitrary `parts`; `_validate_rs` (`round26_round30/verifier.py:20-44`) accepts private actions and only requires disabled-stuttering (which this spec satisfies: at q1 both actions are disabled and both steps are `1→1`).
  `replicated_network` builds component 0 with table `a:(1,-1)` and component 1 with table `b:(1,-1)` (`core.py:232-247`). Replaying the BFS of `verify_network_realization` (`round26_round30/verifier.py:262-278`) by hand: `(0,0)` matches `Q.obs[0]=((0,0),3)`; action `a` gives config `(1,0)` with `state_to_q=1`; at `(1,0)` the enabled mask is `2` (only `b` enabled via component 1's state 0) while `Q.obs[1]=((0,0),0)` ⇒ **`(False, {'error':'observation_mismatch'})`**. So the construction does **not** realize Q, and the singleton-diagonal claim fails independently: for `S = spec_from_model(1, 2, 0, [[1],[1]], [((0,0),1), ((0,0),0)])` with `parts=(frozenset({0}),)` the realization *succeeds* but the fiber is `E_1={(1,0)}`, not `{(1,1)}`.
- **Why it escaped the tests:** both tested instances satisfy the missing hypothesis — Round-32 `PARTS = (frozenset({0,1}),)*7` (`round26_round32/counterexample.py:15`) and `chain_spec(2,3)` with `parts=(frozenset(range(k)),)` (`round26_round30/core.py:543-553`), and the diagonal spec likewise uses `(frozenset({0,1}),)`. Every action is jointly shared, so the diagonal is invariant. The only documented hypothesis is "disabled stuttering", which is necessary but not sufficient.
- **Smallest fix (no new theory needed):** amend the scope sentence in (a) `claims.tsv` R33LOSS-06, (b) manuscript §4 Theorem 4, (c) the `note` strings in `core.memory_examples` / controlled `results.json` regeneration, and (d) `report.md`, to: "for any finite availability specification **whose every action has the full component set as its participant set** (no private/proper-subset actions) and whose disabled actions stutter, … realizes Q at profile (R,...,R) with singleton **diagonal** fibers and is projection-lossless". Optionally add one negative test in `memory_examples` (the spec above) recording `verified is False`, and keep the `constant_fiber_lossless` Lean attribution (it is a pure fiber lemma and stays valid).

---

### Finding: P2 — R33LOSS-04 attributes the general "full cube at every r<k" claim to Lean `parity_general_not_lossless`, which only proves level 1

- **Location:** `claims.tsv` R33LOSS-04 (claim text and "strongest_objection" column: "General parity extension is Lean-proved for all k>=2 (parity_general_not_lossless)"), manuscript §2 ("…with Lean proofs `rClosure_antitone`, `rClosure_full_eq`, and `parity_general_not_lossless`"), Lean `CausalProjectionLoss.lean:233-235` — the theorem is only `boxClosure (parityEven k) ≠ parityEven k`.
- **Evidence:** the general `∀ r<k, rClosure r (parityEven k) = univ` / `loss = 2^(k-1)` statement is not in the Lean file (grep: no `rClosure` theorem over `parityEven`). The mathematical claim is true (extension argument) and the k=2..6 Python verification is real, and the `theorem_map.tsv` row is correctly narrowed — so this is an attribution/wording defect only.
- **Smallest fix:** either add `theorem rClosure_parityEven_eq_univ (k r : Nat) (hk : 2 ≤ k) (hr : r < k) : rClosure r (parityEven k) = Finset.univ` in Lean, or narrow the claims/manuscript sentence to "Lean proves level-1 non-losslessness for all k≥2; the r<k full-cube/loss `2^(k-1)` conclusion follows from the elementary coordinate-extension argument and is verified exactly for k=2..6".

---

### Finding: P2 — R33LOSS-09 and `audit.md` overstate what the standalone verifier recomputes

- **Location:** `experiments/round26_round32/round33/verifier.py:43-84` (`verify_package`), `verifier.py:52` (`if k > 5: continue`), `claims.tsv` R33LOSS-09 ("reconstructs box closure, hierarchical closures, loss witnesses, corners, parity samples, invariant checks and memory/diagonal certificates"), `notes/round26_round32_round33_audit.md` ("standalone verifier recomputes **all** certificate fields").
- **Evidence:** the standalone verifier independently recomputes only (i) `_independent_closure` on the certificate's own `counterexample.fibers` (totals 1/1) and (ii) parity level losses for `k ≤ 5`; it then asserts literal expected values for `corner_witness` (`q=='5'`, `missing==[2,2]`, edges `[[1,2],[2,1]]`) — the recomputed `corners` list at `verifier.py:36-38` is discarded — and it accepts `invariants.ok`, `memory.ok`, `diagonal_family.ok`, `bipartite_exhaustive.ok` purely as `True` flags. There is no tamper case for `parity_samples` (so a corrupted `parity_samples[k=6]` row is undetected by `check_round26_round33_projection.py`), and `counterexample.fibers` is never compared to Round-32 `RHO`. Claimed "loss witnesses" are not in the certificate schema at all.
- **Smallest fix:** reword to "recomputes box closure, corner witness consistency, and parity level closures (k≤5) from raw certificate fibers, and rejects 12/12 tampered certificate flags/values"; add one `parity_samples` tamper key and lower the `k > 5` cutoff (or add a check `cert['counterexample']['fibers'] == fibers_from_RHO`).

---

### Finding: P2 — R33LOSS-05 wording exceeds the checked invariants, and "minimal star size 2" has no committed artifact

- **Location:** `claims.tsv` R33LOSS-05 ("per-residual projection and level closure sizes are invariant … minimal star=2"), `core.py:209-221` (`invariant_checks` compares only `all_lossless_level1`, `total_loss_count`, `worst_fiber_loss` and the sorted per-residual `loss_count`), `results.json` `checks.projection_loss.invariants` (only those three scalars), `lab.py:12-22` (certificate omits `witnesses` and `minimal_star_size`).
- **Evidence:** grep of `results.json`/`worker_results.json` shows no `minimal_star_size` or `witnesses` field anywhere; the certificate schema (`lab.build_certificate`) is `{sizes, fibers, loss_count, worst_loss, lossless, corner_witness}`. The manuscript §3 "minimal star size 2" and report "minimal star 2" are correct by hand computation but machine-unbacked.
- **Smallest fix:** either add `minimal_star_size` and the per-level `closure_size`/`projection`-cardinality comparison to `invariant_checks` + certificate, or trim the claim to "loss counts and losslessness flags are invariant, and closure sizes are preserved by construction (a bijection on local states)".

---

### Finding: P2 — vacuous/misnamed diagnostic and dead code in `core.py`/`verifier.py`

- `core.py:108` returns `'decomposable_level_all_fibers': max_level`, computed as the max over *all* (fiber, level) pairs — since `r=k` is always decomposable (`J_k=E`), this field is identically `k` and does **not** mean "level at which all fibers are decomposable". It is unreferenced by any claim, checker, or results field. Rename to `decomposable_level_max_any_fiber` or compute `max{r : ∀ q, J_r(E_q)=E_q}`.
- Dead code: `core.k2_corner_criterion` (`core.py:130`, unused; `exhaustive_bipartite_checks` uses `is_box_fiber`), `relabel_instance`'s `invs` (`core.py:198-202`, unused), `verifier.py:36-38` `corners` list, `claims.tsv` R33LOSS-10 evidence path `tools/check_round26_round33.py` (actual path is `experiments/round26_round32/round33/check_round26_round33.py`).

---

### Finding: P2 — R33LOSS-10 provenance sub-claims lack a Round-33 artifact; git-level preservation is only enforced by a checker I could not run

- **Location:** `claims.tsv` R33LOSS-10 ("… reconciled STATUS/report/workers/audit/theorem map/claims and **stage-1 discoveries**; preserved Round-26–32 checkers plus **quick gate pass on clean committed/pushed tree**"), `notes/round26_round32_round33_STATUS.md:8`.
- **Evidence:** Rounds 30/31/32 each committed a quick-gate log (`notes/round26_round30_quick_gate.txt`, `…round31…`, `…round32…`); `find notes/*round33*` returns only STATUS/audit/claims_union/manuscript/report/theorem_map/workers — there is **no** `notes/round26_round32_round33_quick_gate.txt`, and no file matching "stage-1 discoveries". Both sub-claims are therefore prose-only for Round 33. Also the evidence column cites `tools/check_round26_round33.py`, which does not exist at that path.
- **Smallest fix:** commit the Round-33 quick-gate log (or drop the "quick gate pass" wording), delete "stage-1 discoveries" or point to its note, and correct the checker path in the claim's evidence column.

---

### What I could not verify (must be run by the supervisor)

No shell was available in this session, so these remain unverified claims (not findings):

```
python3 experiments/round26_round32/round33/check_round26_round33.py --json
python3 experiments/round26_round32/round33/check_round26_round33_projection.py
python3 -m experiments/round26_round32.round33.run_all
python3 -m experiments/round26_round32.round33.worker_harness
python3 tools/check_round26_round32.py --json
pytest -q round26_tests/test_round32_contract.py round26_tests/test_round32_counterexample.py \
          experiments/round26_round32/round33/test_round33_contract.py
(cd proofs/lean_mathlib && lake env lean round26_metadata/Round32/Round33/CausalProjectionLoss.lean)
```

Plus one five-line adversarial probe for the P1 finding (expected `ok is False`, `error == 'observation_mismatch'`):

```python
from experiments.round26_round28.core import spec_from_model, network_to_json
from experiments.round26_round29.core import from_availability_spec
from experiments.round26_round30 import verifier as v30
from experiments.round26_round32.round33.core import replicated_network
S  = spec_from_model(2, 2, 0, [[1,1],[1,1]], [((0,0),3), ((0,0),0)])
RS = from_availability_spec(2, (frozenset({0}), frozenset({1})), S)
ok, info = v30.verify_network_realization(v30.residual_from_spec(RS.orig, RS.parts),
                                          network_to_json(replicated_network(RS)),
                                          expected_profile=[RS.R]*RS.k)
print(ok, info.get('error'))
```

---

### Merge verdict: **BLOCK**

One P1: as written, `proved` claim R33LOSS-06, manuscript §4 "Theorem 4", `results.json` memory note, and the report assert an unconditional replicated-realization theorem that is false for availability specs with private/proper-subset-participant actions — a spec class this repository's own `from_availability_spec`/`_validate_rs` actively supports, and which is simply untested here (all three tested specs have fully shared actions). The fix is a small scope correction in four text locations plus (optionally) one negative test case; the underlying mathematics for the restricted scope is sound. The remaining six P2 items are wording/evidence-precision and dead-code cleanups, none affecting the numeric results, which I independently re-derived and found consistent.