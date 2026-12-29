## Review

I inspected the exact diff/files listed, the enumeration code, verifier, blinded pipeline, adversary, observers, Lean file, tests, and spot-checked independent lanes (A1, C1). Findings below.

**Correct (verified):**
- **256-world enumeration numbers are sound and independently recomputed.** Hand-check confirms `distinction_closed=64` (F(1),F(2)∈{1,2}), `static_viable=112` (256−144), `periodic_viable=16` (F(1)=2,F(2)=1). `verifier.py::_enum` recomputes independently and matches `results.json` / `claims.tsv` / manuscript exactly.
- **Isolation / no leakage / prediction-before-reveal are real.** `run_blinded_pipeline.py::sandbox_run` copies only `public_corpus.json` into a temp dir; `audit_observer` AST-audits imports/identifiers; `verifier.py` checks public schema is exactly `{case_id,max_depth,traces}`; predictions are written before `evaluator.evaluate` loads `hidden_truth.json`. No `hidden_truth`/`world_models` reach observers.
- **Lean is clean.** `OrganizationFoundations.lean` has no `sorry`/`admit`/`native_decide`/`unsafe`/custom `axiom`; `identity_fails_repair` and `constant_map_repairs_bool` are sound; `twoState_residual_distinguishable` is a concrete nonvacuity witness (`w=[]`, `decide`).
- **Scope/preservation.** Manuscript keeps logical-viability vs evolutionary-selection distinct and makes no physics/agency/priority claims; `check_stage1.py` enforces additive paths and unchanged root `claims.tsv`; source ledger records verification debt.
- **Independent lanes substantive** (A1, C1 are ~10–27 KB with concrete definitions/counterexamples).

**Finding: P1 — Hidden repair class is a random coin flip, so "non-identifiability" is vacuous.**
`world_models.py::generate_moore_corpus` assigns `hidden_repair = bool(rng.randrange(2))` independent of the machine, and BOTH observers hardcode `hidden_repair_class_candidates = ['nonrepairable','repairable']` (`observer_a.py`, `observer_b.py`). Therefore `compatible_set=18/18, unique=0/18` and the "indistinguishable pair" are true by construction, not a result about observation. This contradicts the claimed status: `claims.tsv` ORG1-04/05 ("proved … non-identifiable … certified"), `report.md` ("proving observational underdetermination"), `manuscript_sustained_organization.md` §3 ("the blinded pair proves hidden implementation/repair structure is not recoverable"). *Smallest fix:* derive `hidden_repair_class` from an explicit structural predicate on the hidden `delta`/output (a real damage/repair property), let observers emit an inferred candidate set, and/or soften the manuscript/claims to state the annotation is unobservable **by construction**.

**Finding: P1 — Indistinguishable-pair certificate is hardcoded `True`.**
`adversary.py::main` sets `'pair_certificate':{'same_public_traces':True,…}` unconditionally; `verifier.py::verify_package` trusts that hardcoded field (`adv.get('pair_certificate',{}).get('same_public_traces') is True`). The genuinely computed `pair_equal` is used only for `indistinguishable_pair_certified`. *Smallest fix:* set `same_public_traces = (r0['traces']==r1['traces'])` and have the verifier recompute equality from `adversarial_public_corpus.json`.

**Finding: P1 — Generativity controls are hardcoded `False`, not evaluated by the certificate.**
`world_models.py::generativity_witnesses` computes `generative` only for the main model; `static_generative=False` and `noise_generative=False` are literals, and `static_actions`/`noise_actions` are never tested. `claims.tsv` ORG1-03 and report claim "static and noise controls fail the explicit certificate." *Smallest fix:* extract one `is_generative(role, actions, viable)` predicate and apply it to the witness, static, and noise models.

**Finding: P2 — Lane-count inconsistency.** Directory has 24 lanes (A1–A6, B1–B6, C1–C6, D1–D6); `claims.tsv` ORG1-07 / `report.md` / `manuscript` / `ROSTER.md` say 24, but `STATUS.md`, `audit/adversarial_review.md`, and `NECESSARY_ORGANIZATION_PROGRAM_II.md` say 22. Harmonize to 24.

**Finding: P2 — `residual_distinguishable_ne` is near-tautological** (`rintro rfl; exact hw rfl`); valid but thin, and `theorem_map.tsv` frames it as a stronger lower-bound theorem. `profile_exact=18/18` is likewise definitional (both observers recompute the public `residual_profile_from_traces`); the only non-trivial content is the auto-true bound `max classes ≤ n_states`. Worth wording down.

**Finding: P2 — Some lanes reference a "context.md" and three-cell GF(2)/tensor-rank framing** (e.g. `C1_adversarial_vacuity_counterexamples.md`) not present in the delivered Stage-1 artifacts — real math, but signals template/context reuse; note for traceability.

**Merge verdict: BLOCK** — no leakage/regression and enumeration/Lean/isolation are solid, but the three claimed "certified"/"non-identifiable" results that this review was asked to confirm (hidden-repair non-identifiability, indistinguishable pair, controls-fail) are currently vacuous or hardcoded rather than computed; all three are small, local fixes plus claim wording.
---

# Rework Applied
- hidden_repair_class now computed by `self_maintaining_structural(delta)` (unique terminal SCC incl unreachable states); observers no longer predict it; evaluator scores abstention; adversary constructs exact pair: 2-state unique-terminal-SCC vs 3-state unreachable absorbing state with identical public traces.
- pair certificate computed dynamically from actual public traces and structural classes; verifier independently recomputes terminal SCCs from stored delta/output.
- generativity shared predicate `_is_generative` evaluated on main witness, static control and noise control; verifier independently recomputes controls from stored roles/F/actions.
- lane count 24 harmonized; passive counts 5 (`000`) / 5 (`111`) vs active 7; claims wording softened where profile is definitional and residual_distinguishable_ne described as basic non-equality/state witness.


# Final Rework Status (c96dc063+)
This file records the prior independent review and the subsequent rework; the current delivered package has been changed to held-out version-space lab, structural terminal-SCC class, centralized control, verified source URLs/DOIs, 3 SVG visualizations, expanded Lean including cardinality/GenerativeAt/ResourceBound theorems, and harmonized docs. Final checker/test/verifier rerun: check_stage1 PASS, pytest 3 passed, verifier 21/21 tamper rejections.
