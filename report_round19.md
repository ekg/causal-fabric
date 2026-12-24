# Round-19 report — A Theory of Necessary Organization

**Goal:** `my1iw0mq-g0uowm` · **status:** integrated, independently audited, remediated; final quick reproduction and push recorded by the completion snapshot.

## Scope and model

Finite deterministic acyclic message networks with finite input set `X`, deterministic local gates, declared finite alphabets/topology, free fanout/uncharged boundaries, integer class capacities and exact ceiling-bit accounting. Empty meet is `top = X × X`; spacetime/feedback uses declared time-unrolling; local relaxations are cost-preserving lower bounds; finite caps certify finite facts only. Tier 1 classical/unrestricted, Tier 2 bounded finite exact, Tier 3 analytic/all-`n` within declared regime.

## Research lanes (8) and key results

| Lane | Claims/tests | Main result |
|---|---|---|
| `round19_foundation` | R19FND-01..12 / 24 | local quotient-factorization `⋂ker(m_i)⊆ker(m_e)`, global fixed-DAG realization equivalence, meet propagation, capacity lattice CSP, exact solver `7,425` calls, 15 brute-force-checked instances, 8 realization + 7 infeasibility certificates, minimal infeasible examples |
| `round19_distinctions` | R19DIST-01..13 / 25 | continuation equivalence and quotient `D_E(A)=X/~_A`, universal minimality, finite separating subfamily, adaptive closure, DFA/communication/matroid/causal-cut censuses, non-canonicity/failure catalogue |
| `round19_gap` | R19GAP-01..16 / 16 | relaxations R1/R3/R2/R4/R4*/R4c, chain/tree/diamond exactness, 512-network census, minimal 3-edge counterexample (`Delta=1` bit), corrected `G*` `2048` profile `(2,2,2,4,4,4,4)` vs R4* `1458` (diagnostic `log2(1024/729)`), collision bound `R4c=2048` closing combined gap, exact product additivity, labeled distinct-only `2916` historical variant |
| `round19_algebra` | R19ALG-01..09 / 13 | linear kernel/rowspace dictionary, partition-to-rank losses, AND non-coset, 8-point Ingleton `2592>2500`, field-dependent `U_{2,4}`, CA transfer-ring/flattening recovery |
| `round19_resource` | R19RES-01..09 / 10 | 13 exact resource fields, cut/path bounds, BASE star normal form/q-only region, serial/product/direct-sum/shared-prefix/broadcast/amortization laws, locality tradeoffs |
| `round19_ca_recovery` | R19CA-01..13 / 14 | exact CA/transducer embedding, Rule-150 matched spectra/intrinsic costs, `D_1(S^sP_n^j)=j+min(s,n-s)`, `D_1(Q_n)=ord(P_n)-1`, cone attainment `n=5`/`2^A`, product-box `3dN` communication forcing depth `d` vs propagation 1, open `sup ord(P_m)/m` |
| `round19_cybernetics` | R19CYB-01..12 / 9 | finite interaction frames/partial observation/feedback unrolling, blockwise hitting/Helly theorem, integer Ashby bound under column injectivity, deterministic good-regulator separation/converse, belief DP, bounded probe/memory/adaptation censuses |
| `round19_prior_art` | R19AUD-01..16 / 8 | 27 sources, 9 searches, 31 fetch records, 13 clashes, 12 novelty verdicts; classical anchors and Revision-2 scope corrections |

## Independent audits and remediation

- `round19_core_audit` (R19CAUD-01..12): 14/14 checks; 31 confirmed / 9 qualified / 0 refuted / 3 open; 2 moderate/6 minor/1 informational discrepancies.
- `round19_applied_audit` (R19AAUD-01..12): 12/12 checks; 50 verdict rows, 11 discrepancies (historical D1–D6 recorded and remediated).
- `round19_manuscript_audit` (R19MANA-01..15): 9/9 checks; historical 15 discrepancies (1 high D01, 7 moderate D02–D08, 7 low D09–D15) with remediation verified; all 19 theorem/proposition blocks carry proof/QED and Tier tags; numeric cross-check 64/64, spot checks exact.

**Coordinator remediation applied and preserved:** audit-lane citations; Zhang–Yeung DOI `10.1109/18.681320`; `0/4` one-state controllers (not `0/256`); AND two-class/[1,3] wording; exact 13 resource-field list; Theorem 7.1 active-coordinate strictness; split Theorem 7.2 proof/QED; bibliography custody/lane pointers; explicit Tier tags; finite-interface subtitle/abstract; repo-relative manifest keys; normalized R19GAP statuses; R19ALG-05 subset labels; certificate wording. All historical discrepancy/verdict ledgers remain intact.

## Baseline repair addendum (Round 20)

Independent multiset enumeration with replacement over all 15 partitions (116,280
multisets, constants allowed) gives `G*` optimum `2048=2^3·4^4`, not `2916`: the
witness `0011,0101,0110,0123,0123,0123,0123` has all pairwise meets discrete and
product 2048.  Distinct-only `2916` is retained solely as a labeled historical
variant.  R4* remains 1458; exact R4*-only diagnostic log-gap is
`log2(2048/1458)=log2(1024/729)` (~0.4902 bits; distinct from ceiling-bit sums),
and the collision bound `a(1..4)=(6,2,1,0)`, `sum a<=6`, `(prod)^2>=2^22` gives
`R4c=2048`, closing the combined bound on `G*` and all 22 declared pairwise rows.
Product additivity of `C_realizable` remains proved, giving `Delta_combined=0`.
Refuted old claims and arithmetic typo `2916=2·3^6` are preserved in
`experiments/round19_gap/historical_ledger.md`; core and manuscript audits were
updated.

## Manuscript

`manuscript_necessary_organization.md`: 19 theorem/proposition blocks, 19 proof/QED blocks, all blocks claim-bound and Tier-tagged, certificate map for all 11 Round-19 lanes, primary/classical references and scope disclaimer (no completed universal theory, priority, physics/quantum-SR, biology/agency claim). Open problems preserved: capacity-CSP closed forms/complexity; superlinear single-gadget relative gap and Tarry `OA(36,4,6,2)`; canonical interfaces under costs/restrictions; infinite-`X` compactness; combined resource all-`n` surfaces; nonlinear matched pairs; general universal characterization beyond declared classes; preserved Round-18 frontiers.

## Final snapshot

- Claims: **5,285 total**, **135 Round-19** (106 proved, 27 independently reproduced, 1 refuted, 1 conjectural).
- Lanes: 11 Round-19 (8 research + 3 audits); **88 Round-19 manifest hashes**; historical Round-18 561 hashes/86 lanes preserved.
- Tests: **4,471 tests / 352 files** (153 targeted Round-19 tests / 11 files).
- Full verification: `REPRO_JOBS=16 bash tools/reproduce.sh --quick` — 0 failures (final log recorded at completion).
- Exactness/provenance: exact int/Fraction/GF(p)/partition arithmetic; no floats/RNG/clock/third-party/sibling imports in evidence modules; all caps/fields declared.
