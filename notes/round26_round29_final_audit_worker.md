Overall: **PASS** (no P0/P1 blockers; 4 P2 findings). Read-only audit; no files edited.

**Gates verified**
- `tools/check_round26_round29.py --json`: **PASS** — 8/8 lane checks, 7 Lean theorems and 7/7 statement checks, 9 claims, 12 sources, 21 diff paths.
- `tools/check_round26_round29_cover.py`: **PASS** — both components, 26 candidates, zero valid families through size 5, 5 valid size 6.
- Preserved checkers `check_round26_round28.py`, `check_round26_round27.py`, `check_round26_all.py`, `check_round26_lean.py`: all **PASS**.
- `pytest round26_tests/test_round29_contract.py -q`: **2 passed**.
- Lean direct compile: exit 0, warnings only; forbidden tokens absent; independently probed all 7 declarations: statements correspond to theorem map, axioms only `propext`, `Classical.choice`, `Quot.sound`.
- `tools/verify_manifests.py` and `tools/check_necessary_organization_lean.py`: **PASS** (`theorem_count=180`).

**Independent recomputations**
- Rebuilt six-event residual system from causal relation: 12 downsets/minimal quotient classes; independent candidate families exactly 26/component; certificate masks, initial masks, step targets, family counts and `candidate_digest`/`checked_digest` all match persisted `certificate_data`; independent enumeration confirms 0 valid families ≤5 and 5 valid size-6 families per component.
- Persisted 6×6 witness: product BFS and refinement criterion pass, 12 reachable configurations → exact `[6,6]`.
- k=4 witness: `[2,2,2,2]`, product BFS equal, 16 reachable, quotient 2.
- Replacement: oversized component genuinely 8 reachable states, replacement canonical 2 states, other `LocalChoice` is the canonical 2-state toggle and is unchanged by construction; both networks realize availability.
- Generated crosschecks: 1 fixed shared-action case (`A ready=True`, `B ready=False` at mask-0 residual 1, bounded profiles `[[1,3],[2,3]]`) + 6 generated feasible + 3 generated infeasible (all `disabled_not_stutter`, empty bounded) + 2 k=3 generated; all 12 rows internally consistent.
- `general_pareto_by_cutoff` present, executed, calibration `R=1`, cutoff 2, Pareto `[[1,1]]`, bits `[[0,0]]`.
- Sources: 12 records; both quote SHA-256 values match quote strings.
- Preservation: root `claims.tsv` byte-identical to baseline `29b4bd0`; all 21 added paths in allowed prefixes; clean tree; `HEAD == origin/main == fdff421...`; no staged files.

**P2 findings**
1. **Stale false justification.** `experiments/round26_round29/core.py:285`, `lab.py:66`, and `data/results.json:1002` (`six_event_exact_pareto.note`) still claim every arbitrary local compatible set is a union of canonical blocks and that this is true here. This is false (e.g. component-0 closure `{2} ⊂` block `{0,2}`), as the archived audit noted. Does not invalidate `[6,6]`: it is independently certified by the general cover lower bound (min ≥6) plus the verified 6×6 witness; manuscript §4 and claims R29AVL-03 state this correctly.
2. **Lean C3 instance scope.** `shared_mask0_collective_refusal` verifies the hand-defined `VS` rather than `viewSet C3`; the `q1` set `{1,2}` matches the actual view set, but `VS` at `q2` `{1,2}` differs from the exact view set after successful history `aba` (`{2}`). Lemma is true/nonvacuous and KEY check passes; wording could explicitly call `VS` an explicit witness rather than a derived view set.
3. **Standalone verifier scope.** The cover verifier trusts the supplied 26 candidate masks (asserts count only); candidate-family exhaustiveness is not re-derivable from `certificate_data` alone (no spec transition table). Independent re-derivation from the spec confirms the 26 masks are exhaustive.
4. **Archived worker artifact clarity.** `notes/round26_round29_audit_worker.md` reports old candidate `706f99c` values (6/6 checks, 8 Lean declarations) without an inline commit header; audit/report/workers notes explain it as archived verbatim. Minor archival clarity issue only.