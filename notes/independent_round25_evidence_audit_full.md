# Round-25 evidence audit (static inspection at HEAD `32667cc`; I did not re-run builds/tests)

Scope reviewed: `manuscript_round25_memory.md`, `manuscript_necessary_organization_round25.md`, `report_round25.md`, the four `round25_*` `core.py` files and results, `proofs/lean_mathlib/NecessaryOrganizationMathlib/Round25/*.lean`, Round-24 `CausalDelay.lean`/`CausalProjective.lean`, `round25_sources` ledger/novelty data, and the pinned `cadence-lean` sources.

## 1. Verified claims

- **Collision converse `m ≤ (q+1)q^D`** — *supported*. I re-derived the proof: C-S lower bound `≥ m q^{-(D+1)}`; first-symbol split gives `C(h) ≤ (1−q^{-2}) + q^{-2}Σ_{x∈[q]^2} L_D(hx)` with `L_D(hx) ≤ q·C(hx)` (the omitted elementary step, true by C-S over the appended coordinate), hence `≤ (1−q^{-2}) + q^{-1}avg_x C(hx)`; iteration gives `(q+1)/q`. Lean `CausalDelay.collision_upper_bound` proves the analytic/algebraic step **conditionally** on the recurrence and bounds. Confidence: high.
- **Saturation equality conditions** — *supported*. `m=(q+1)q^D` forces equality in both inequality steps: every `p_i(h)=q^{-(D+1)}`, uniform fibers (`q^{D+1}` per word), and exactly one colliding stream for every length-`(D+1)` continuation pair with differing first symbol. Equality also forces `L_D(hx)=q C(hx)` (automatic from uniform word prefixes). Confidence: high.
- **Memory theorem `S ≥ q^{2D}`** — *supported mathematically*. I checked the window alignment carefully: `t_0 ≤ D−1`, window `W` spans `t_0..t_0+D`, divergence segment `t_0..D−1` (≥1) and future segment `D..t_0+D` (length `t_0+1≥1`, a prefix of the saturation window from the merged state). Same-future case identifes unique `i`; independent-future case forces `i`'s future prefix constant, contradicting uniform/nonconstant output at the merged state. No linearity or stationarity used; time-varying states handled per-time. Confidence: high.
- **D=1 erratum (`b∈F_q`, not only `b=0`)** — *supported*. Round-24 note line containing "the second class has `b=0`" is genuinely present (and wrong); `CausalProjective.secondClass D = Fin D → F` has size `q^D` (at `D=1`, `q` constants); Python `d1_errata_check` verifies valuation 1 for all distinct `b,b'` (`q=2,3,5`) and `round25_memory` decoder endpoints pass for `q=2,3`. Confidence: high.
- **Projective construction attains `(q+1)q^D` and `q^{2D}` states over `F_q`** — *supported for finite fields* (prime-power `q`). `CausalProjective` proves cardinality and `detPS = z^k u`, `C·M = z^k I` with `k≤D`; Python state/decoder/synthesis checks pass on q=2,3, D=0,1. Confidence: high for prime-power `q`.
- **D=0 rigidity/MOLS q=2,q=3** — *supported*: 3 partitions/max 3 (OA(4,3,2,2)); 280 partitions (`9!/(3!^3·3!)`)/max 4 (OA(9,4,3,2)); q=6 caveat correctly appears in R25MEM-11 objection. Confidence: high.
- **Cadence source mirror** — *supported*. I read actual `~/cadence-lean/Cadence/{Recursion,Now,Arrow}.lean` at HEAD `1c12b0aac19ad75ce3cd03a8bea42ab77ff62640` (matches pin): `termTest` order, `step`, `run`, `now`, `present_strictly_advances` match the Lean/Python mirrors semantically (Lean renames `n→passCount`, `I→integrator`; equations identical). Confidence: high.
- **No priority claim** — *supported*: every novelty verdict is hedged and includes contrary evidence; R25SRC-02/R25REQ-10 are explicit. Confidence: high.

## 2. Contradicted claims

- **"Maximum stream count `M_q(D)=(q+1)q^D`" / "`S_min=q^{2D}`, `M=(q+1)√S_min` at maximum-capacity points" for general `q≥2`** — *contradicted as stated* (manuscript abstract/§2/§4, report; R25MEM-02/03/09 wording). The converse is an upper bound for all `q`, but achievability needs a field (`F_q`, prime power). At `D=0`, equality `q+1` is equivalent to an affine plane of order `q` / `q−1` MOLS; for `q=6` (Tarry; Bruck–Ryser–Chowla) at most 3 orthogonal balanced partitions exist, so `M_6(0)≤3<7` and `(q+1)√S_min=7≠3`. Only R25MEM-11's "strongest_objection" and R25MEM-03's "finite field" assumption partially disclose this. Confidence: high (verified by retrieval; source_check auto-rating was "unclear" but a retrieved BIRS passage states the `2+1=3` count for order 6).
- **Report "19 content-validated primary files"** — *contradicted*: ledger has **21** records (18 inherited Round-24 + Shannon 1948 + two Myhill–Nerode PDFs; 20 fetched + Cadence snapshot), `results.json` `checked: 21`, `notes.md` = 21, R25SRC-01 = 21, `test_round25_sources` asserts 21. Confidence: high.
- **Results field `raw_heights {"base":3,"refined_chain":4}`** (`round25_networks/core.py`) — *contradicted by its own computation*: poset `{0→2,1→2}` has height 2, refined `{0→3→2,1→2}` has height 3. The computed `base_height/refined_height` are discarded; the field is hardcoded and not in `ok`. Confidence: high.
- **Report Lean counts "37 public declarations, 8 statement-token correspondences"** — *inconsistent*: I count 38 theorem/lemma declarations across the four modules, and `check_round25_lean.py` has 9 `exp` entries. Low severity. Confidence: medium-high (static count).

## 3. Weak / unclear / unsupported claims

- **Lean memory theorems' scope**: `memory_lower_bound_D1` and `memory_lower_bound_general` are valid conditional proofs, but they **assume** saturation (`Saturated`/`SaturatedD`: uniform or surjectivity + exact-one) at *every* state, and the encoder model is **time-homogeneous** (one `step`/`out`), whereas the paper claims time-varying encoders. Thus Lean proves "saturation ⇒ state injection", not "max capacity ⇒ saturation ⇒ state lower bound". R25REQ-04 honestly marks this open; MM-R25-01/04 do not mention the time-homogeneity restriction. Confidence: high on static reading.
- **R25MEM-04 objection "algebraic inverse identity plus Lean operational/decoder bridge"**: inaccurate — there is **no** Lean operational decoder bridge; `CausalProjective` proves only the formal-series algebraic identity, and R25REQ-04 lists the operational decoder bridge as open.
- **`round25_memory/core.py` `state_construction_check`**: for `D≥2` (grids (2,2),(2,3),(3,2)) the full-table branch is skipped (`longs=None`); only 4 sampled emissions are checked and `sufficiency_ok` remains trivially `True`. Yet results report `state_sufficiency_same_state_same_outputs: true`, and R25MEM-03 says suffix-state output sufficiency is "verified on declared grids". Unverified for `D≥2`. (The mathematical fact is true; the certificate is vacuous there.)
- **`suboptimal_resource_tradeoffs`**: `decoder_window_bound` values (`q^{2D+2}`, `q^{4D+2}`) are hardcoded and never checked; R25MEM-09's `q^{4D+2}` is inherited, not certified here. `resource_region_table`'s `bits_formula_matches` compares identical expressions; `M_equals_(q+1)_sqrtS` is a trivial `isqrt` identity.
- **`round25_networks`**: `causal_cut_calibration`'s `M=(q+1)q^D` comparison is tautological (only history counts computed); `cut_residual_characterization` is a defined-in example plus uniqueness of an injective `stateOf=h`; Lean `CutResidualCompatible → Injective` is essentially one line from the definition, not a substantive characterization (R25NET-07 wording overstates). `scalable_order_channel_family` `ok` checks only count equalities; `hidden_order_bits` is ceiling bits while R25NET-06 says `log2(k!)`.
- **`round25_cadence_refinement`**: `two_node_flow_refinement` adds the two "message flow" edges to `local_edges` before checking they are in the closure (tautological); flows are synthetic edges with no payload. `operational_trace_refinement`'s `residual_inj` is vacuous because all prefix states are distinct; cuts/frontiers/boundary are trivial for a total order. Lean `passEvents_trace_causal_refinement` proves only properties of an abstract `Fin n` chain (n = list length), not a connection to passEvents content; `independent_trace_commutation`, `message_order_not_reversed`, `charged_order_alphabet_card`, `binary_order_channel_count`, `localPassPrec_strict` are list/arith/cardinality trivialities.
- **`round25_sources` novelty check**: `novelty_matrix_conservative` verifies only row count, IDs, verdict/contrary-evidence presence, and string hedges — no content/support validation.
- **`finite_prefix_and_state_hierarchy_check` (R25MEM-08)**: "prefix finite realizability" is a near-trivial existence check; the periodic simulation is a constructed example, not a general realizability test.

## 4. Material source-quality concerns

- **21 records, not 19**; the report's count is stale/wrong and test/claims contradict it (see §2).
- **Novelty-matrix URL/theorem-label relevance is thin/partly mismatched**: N25-02 (saturation equality) → arXiv:1104.3602 (four-variable non-Shannon inequalities); N25-03 (projective erratum) → arXiv:1901.07476 (copy lemma); N25-06 (observable order charging) → Shannon 1948; N25-08 (open memory region) → arXiv:1104.3602. These are generic context links, not theorem-level prior art for the rows they annotate. Topical rows are only N25-01 (Myhill–Nerode course handout), N25-04 (Cadence repo), N25-07 (anytime codes). Because no priority claim is made, this is a **weak-support**, not overclaim, issue.
- **Validation is structural**: file SHA/size, normalized quote substring/hash, title-token overlap, metadata presence. It does not resolve URLs/DOIs or verify `theorem_labels`/versions against sources. Two Myhill–Nerode sources are non-peer-reviewed lecture notes; `AIRR_ERIKSSON_2026` is a caveated screened working paper (not peer-reviewed, future-dated); `CAPACITY_ATLAS_SJ11` is a living webpage. All are caveated in-record.
- **Shannon DOI/URL** verified by retrieval (`10.1002/j.1538-7305.1948.tb01338.x`, Wiley; BSTJ 27:379–423, 623–656, 1948). **Cadence commit pin** verified equal to `cadence-lean` HEAD. **Recursion/Now/Arrow** source text verified to match the mirrors.
- **Reproducibility**: `tools/reproduce.sh --full` does not include any Round-25 (or Round-23/24) lanes; the quick path relies on pytest reading committed Round-25 `results.json`, so the report's "reproduce" does not regenerate Round-25 evidence.

## 5. Missing evidence

- Formal derivation of the collision recurrence/saturation conditions from operational encoder semantics and of the operational decoder bridge in Lean (acknowledged as R25REQ-04 open).
- Time-varying encoder formalization in Lean.
- Independent recomputation of anything beyond `q=2,D=1` saturation (the adversarial audit lane does not re-run the general proof, decoder endpoints, network heights, or source validation independently).
- Verification of the `q^{4D+2}`/`q^{2D+2}` decoder-window numbers within Round-25 evidence.
- Non-vacuous sufficiency check for `D≥2`; real (non-synthetic) two-node message-flow derivation; non-trivial residual/cut-refinement certificates.
- A bounded but source-linked prior-art search for the memory theorem beyond Myhill–Nerode/collision analogies (no priority claimed, so not fatal).

## 6. Material contradictions

1. Report "19 primary files" vs ledger/results/claims/notes/tests **21**.
2. `round25_networks` recorded `raw_heights {3,4}` vs its own poset heights `{2,3}`.
3. Manuscript abstract/§2 "maximum stream count `(q+1)q^D`" / "`M=(q+1)√S_min` at maximum-capacity points" for general `q≥2` vs R25MEM-11's acknowledgment of q=6 nonattainment / construction restricted to finite fields.
4. R25MEM-04 "plus Lean operational/decoder bridge" vs R25REQ-04 listing that bridge as open.
5. Report Lean counts "37/8" vs actual 38 declarations / 9 statement expectations.

No contradiction was found in the central saturation/memory mathematics or the Cadence equation mirror.

## 7. Implications for the original conclusion

**The central result survives with scope correction.** The conditional theorem — *if* a deterministic causal encoder (with all past in accounted state, time-varying/nonlinear allowed) attains `m=(q+1)q^D`, *then* `S≥q^{2D}`, and the projective family over `F_q` attains equality with `S_min=q^{2D}` — is supported mathematically. The overstatement is calling `(q+1)q^D` "the maximum" for general `q≥2`: it is an upper bound; equality is achieved for prime-power `q` (and fails already at `q=6,D=0`). The `M=(q+1)√S_min` identity should be tied to equality-attaining points and prime-power `q`.

**Lean/assumption accounting:** `CausalOperational[General]` genuinely prove saturation⇒state-injection for time-homogeneous encoders (non-tautological, no `sorry`; I did not execute the checker). They do not discharge R25REQ-04, and the manuscript/claims should say so uniformly. `CausalCadenceOperational`/`CausalNetworkTrace` contain mostly calibration-level/trivial theorems; claims R25CAD-02, R25NET-07 and MM-R25-03 should be softened to match what is proved.

**Prioritized concrete discrepancies (most to least material):**
1. Restrict "maximum"/`S_min`/`M=(q+1)√S_min`/construction claims to prime-power `q` (or explicitly to equality-attaining encoders); state q=6/D=0 nonattainment.
2. Disclose Lean hypotheses: saturation assumed at all states; time-homogeneous `step`/`out`; no operational decoder bridge (fix R25MEM-04 and MM-R25-01/04 notes).
3. Fix `round25_networks/core.py` `raw_heights` (remove or compute/assert 2 and 3).
4. Mark `state_construction_check` sufficiency as verified only for D=0,1 (or add a real D≥2 shared-state test) and correct the `state_sufficiency_same_state_same_outputs` field / R25MEM-03 wording.
5. Correct report counts: 21 primary records; Lean declaration/statement-check counts; either include Round-25 lanes in `reproduce.sh` or stop implying `--quick/--full` regenerates them.
6. Mark the `q^{4D+2}`/`q^{2D+2}` decoder-window rows as inherited/unverified; remove tautological `ok` predicates (`bits_formula_matches`, `causal_cut_calibration` M check, `flow_ok`).
7. Soften R25CAD-02/R25CAD-03/R25NET-03/R25NET-06/R25NET-07/R25MEM-08 wording to what the checks/Lean actually prove (trivial totals/blatant definitions).
8. Replace mismatched novelty-matrix URLs/theorem labels for N25-02/03/06/08 with relevant prior art (or mark them explicitly as generic context) and note that the validation is structural only.
9. Add the omitted `L_D(hx) ≤ q C(hx)` step to the manuscript and qualify saturation property 2 as holding for length-`(D+1)` continuation pairs (wording precision only; the proof itself is correct).