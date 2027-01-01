# Round 3 synthesis — Extinction, self-maintained geometry, and broader discovery

*Governing vision: `DIRECTION.md`. Operator acceptance/redirection:
`notes/autonomous_organization/dialectic/stage1/OPERATOR_ACCEPTANCE_20261231.md`;
Round-2/3 orientations. Additive synthesis; no physical/quantum/gravity claims.*

## Central question

Under what conditions can an organization maintain and develop the causal
fabric necessary for its own continued existence? Round 3 completed several
interrupted Round-2 lanes and opened parallel alternative approaches.
Verification snapshot: `VERIFICATION_ROUND3.md` (2027-01-01 snapshot: 213
tests passed; Lean `Round2Central`, `LaneCExtinction`, `Round3Lean` rc0 with
standard axioms). Auditor-corrected lane reruns: B4 13 tests passed
(`b4_verify` 1568 checks/0 errors; results sha `a1542441…`), A6 11 tests
passed (`verify.py` PASS 20 check groups; data sha `87293165…4c1866`), B6 8 tests
passed (`verify_b6` 250/0). Adversarial synthesis:
`ADVERSARIAL_REVIEW_ROUND3.md`.

## What was established (scoped)

- **Extinction/QSD/spectral (A5, A7; A6).** Finite-state transient-block
  identities (survival `S_n=mu Q^n 1`, moments, rational generating function),
  Collatz–Wielandt/row-defect bounds, QSD theory, exact/Sturm-certified QSD
  quantities for 72 small models, and an exact damage/renewal lifetime
  trichotomy in `gamma=alpha-beta`: bounded for gamma<0, superexponential for
  gamma>0, and at gamma=0 bounded for `lambda<1`, polynomial/log/bounded at
  `lambda=1`, exponential for `lambda>1`. At `gamma=0` the exact mean carries
  the `1/lambda` factor: `E1(n)=(1/delta) sum_{j=1}^n lambda^{j-1}/j^alpha ->
  Li_alpha(lambda)/(delta lambda)` for `lambda<1`; at
  `alpha=beta=0,delta=1,lambda=1/2` this gives `2(1-2^{-n})->2`, not `1`.
  Critical transfer is restricted to full-occupancy boxes; a single finite
  seed at `lambda_c(Z)` dies a.s., and critical complete-graph scaling is
  single-seed `~(1/2)log n` versus full-occupancy `Theta(sqrt n)`. Finite
  `rho<1` still absorbs; brackets `minE <= 1/alpha <= maxE` are convexity
  bounds, not sharp lifetime laws. CTMC and UES event measures differ and must
  be declared.
- **Endogenous geometry (B1, B4, B6).** Exact costed register accounting
  (formation `2(n-1)`, maintenance `n+e`), register frontiers, writable-vs-
  blocked damage distinctions, observer-identical/different-maintenance-cost
  worlds, and B6's maintenance-capacity bound. Geometry is idle under writable
  minimal damage; low diameter is either supplied free or paid in registers.
  B4 separates potential graph, realized active-pathway hop metrics, and
  executable conduct-only operational accessibility: an intact-pair witness
  reports zero enabled conduct events (`operational_accessibility` 0, not
  graph distance 1), and prevented/removed controls evaluate the same full
  six-kind event alphabet. B6's capacity condition applies to non-full states
  `1<=k<=M-1`: interior `D(k)=1-pk-p^k` for `1<=k<M`; all non-full states
  `1<=k<=M-1` have positive drift iff `(M-1)p+p^{M-1}<1` (approximately
  `p<1/(M-1)`); full occupancy always has
  `D(M)=1-pM-p^M-(1-p)^M <= -p^M < 0`, with differences
  `D(k)-D(k+1)=p-p^k(1-p)` for `k<=M-2` and
  `p-p^{M-1}(1-p)+(1-p)^M` at `k=M-1`. "Self-built" connectivity still
  activates registers on a supplied potential edge set in the current model.
- **Blinded discovery (C6, C7).** Out-of-sample n=7/8 audits: C4's dynamic
  target is a minority phenomenon (`320/5760` worlds; `P_DYNAMIC_CORE=0/5936`);
  odd-cycle splits complicate geometric interpretation; measurement definitions
  disagree strongly. On C2's 180 worlds, an 18-surface-feature 1-NN reaches
  129/132/132/129, refuting the strong surface-feature impossibility claim;
  provenance leaks and 10 duplicate train/query tables were found; C1/C4 were
  not re-observed. Negative results retained.
- **Necessity/ablation (D6, D7 partial).** Maintenance/self-enabling depth
  separation, source-SCC theorem, and nine tautology-free necessity criteria
  exposing fake cores/predicate encoding. The `MD`/`SED` separation is enabled
  by the declared damaged value `2` (distinct generation `0->1` and repair
  `2->1` rules); under raw reset `1->0` with shared events, single-input-guard
  MGR gives `SED=MD` in all 90 checked worlds (`n=2,3,4`), while multi-guard
  AND-seeding fails in `9/64` worlds (`n=3`) and `1080/4096` (`n=4`).
- **Scheduler information/causal histories (E6, E7).** UE/US/UH law
  separations, selection-attribution and state-feedback bounds, unbounded
  reuse credit from accumulated structure, and exact finite counterexamples
  separating GF/event/site/WF fairness across linearizations of one trace
  (`W_GF2`: 6 linearizations, 2 GF-fair / 4 not), resolving the Round-2 T7
  infinite-linearization question.
- **Infinite/asymptotic dynamics (F5–F7).** Mean-field linear-vs-quadratic
  threshold classification (explicitly mean-field, uniqueness numeric);
  L0–L5 hierarchy separating finite absorption, fixed-horizon persistence,
  growing-horizon metastability, positive recurrence and limit survival;
  noncommuting finite/infinite limits; self-generated-neighbourhood and
  repair-closed colony examples; topology/quenched-disorder robustness map.
- **Foundations (H3, H4).** Reservoir–closure rewriting (trap/siphon/invariant,
  609 checks/18 worlds) and transformation-semigroup foundation (648 checks)
  as independent alternative formulations.

## Incomplete or partial lanes (honest status)

- Still missing/partial: **A3** (exact extinction times note/data), **E1**
  (trace-independence note), **F4** (critical scaling note), **G2 note** (code
  verifies 343/0 but note absent), **G5**, **C5**, **B5**, **B7**, **D5**,
  **E5**, **G6 note/verifier** (code only), and **D7** partial (no verifier/
  README). The interrupted workflow receipts are preserved; absence is not
  counted as success.
- Completed Round-2 repairs: B1, B4, G4 notes/code verified (B4 corrected:
  1568/0 verifier checks, 13 tests, results sha `a1542441…`); G2 code verified
  without note.

## Adversarial boundary and next obligations

No lane yet demonstrates rootless autonomous cumulative organization without
supplied potential connectivity or a seed. Round-4 priorities from the
adversarial review: build one positive rootless costed self-built-link world
with matched geometric/low-diameter fabrics, stochastic damage/repair and
prevented/removed controls; replace vacuous convexity brackets; prove/bound
transfers and limit orders; complete missing G2/G6/A3/E1/F4/C5/B5/B7/D5/E5/G5;
re-observe C1/C4 and preregister multiplicity; and Lean-formalize one
load-bearing theorem with an explicit operational correspondence.
