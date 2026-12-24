# Round-19 applied adversarial audit lane (`round19_applied_audit`, prefix `R19AAUD-`)

Owner: `round19-applied-audit`. Owned paths:
`experiments/round19_applied_audit/**` and
`tests/test_round19_applied_audit.py`.

Commands:

```bash
python3 -m experiments.round19_applied_audit.run_all
python3 -m pytest -q tests/test_round19_applied_audit.py
```

Targets audited (read **only** as committed text/JSON/TSV; never imported,
executed or edited):

* `experiments/round19_resource/**` (prefix `R19RES-`)
* `experiments/round19_ca_recovery/**` (prefix `R19CA-`)
* `experiments/round19_cybernetics/**` (prefix `R19CYB-`)
* `experiments/round19_prior_art/**` (prefix `R19AUD-`)
* root documents `ROUND19_BRIEF.md` (including Revision 2) and
  `manuscript_cellular_spacetime.md` (Round-18 extracted CA manuscript).

All arithmetic in this lane is exact (`int`, `fractions.Fraction`, GF(2)
cyclic bit masks, exact set partitions and restricted-growth enumeration).
No floats, RNG, wall clock, third-party package or sibling-lane import occurs
in owned modules (AST scan, check `A10`). Bounded recomputations certify only
the declared finite target instances/caps (see `results.json`
`conventions.caps`); target all-`n` statements are audited against their
declared analytic proof and remain the target lanes' claims.

---

## 1. Audit design

Each target lane contributes a committed manifest, a claim ledger, a results
JSON and a notes document. This lane performs five independent activities:

1. **Provenance and metadata** (`A01`, `A02`): hash every target file, verify
   manifest `results_sha256`/`results_bytes`, every `source_sha256` entry,
   claim counts, canonical statuses, owners, prefixes, round numbers, duplicate
   ids and target check pass flags.
2. **Independent exact recomputation** of representative central claims from
   scratch (no target code reused):
   * resource lane (`A03`): q-only tables and the named q=6 tradeoff, exact
     n=4 partition/star lower-bound enumeration, chain non-refinement,
     serial/product/direct-sum combination arithmetic, amortization and XOR
     broadcast/edge-charged rows;
   * CA recovery (`A04`, `A05`): local-window/causal-cone partition checks,
     Rule-150 product/closed form/radii for all 38 n<=60, layout-minimized
     coordinates and all-`m` uncertainty, exact multiplicative orders and the
     attainment/ratio table for all 27 n<=43, product-box DP and the
     communication-constrained depth ratio, product tori, and the affine
     2-bit permutation count;
   * cybernetics (`A06`, `A07`): Helly witness and hitting number, exhaustive
     one-shot universes (D=2/3, A=2/3, Z=3), integer Ashby bound and failure
     witnesses, belief DP vs brute force on the 4096-frame T=2 universe,
     probe/memory/adaptation example counts, the 64-model adaptation family
     census, and stored unrolled-DAG class-count sums;
   * prior art (`A08`): source/search/fetch counts, quote and canonical record
     SHA-256 recomputation, metadata completeness, DOI prefix and spot checks,
     and the 22/6/3 fetch-status accounting.
3. **Revision 2, scope and overclaim review** (`A09`): presence of all
   normative Revision-2 clauses in `ROUND19_BRIEF.md`; per-lane scan for
   layered/time semantics, empty meet, integer ceiling bits, prior-art anchors,
   caps and non-claim disclaimers; keyword scan for overclaim terms with
   negation-context classification; manuscript/CA scope alignment.
4. **Discipline** (`A10`, `A11`): AST scan of owned modules and (text-only) of
   target modules for float literals, forbidden and sibling imports.
5. **Verdict ledger and discrepancy register** (`A12`): per-claim verdicts and
   concrete remediation entries.

`data/results.json` is canonical sorted-key JSON with no floating-point
values. `manifest.json` records SHA-256 over all owned sources, claims, notes,
runner, test and results.

---

## 2. Recomputations confirmed (summary)

* **Resource (`R19RES-01..09`)**: every declared `base_memory_table` row for
  q in {2,3,4,5,6,8,9,12} matches exact integer optimizers. The named q=6
  tradeoff is exact: M=6 -> k=1, Q=6; M=3 -> k=2, Q=2*3=6, sum=5 (2^2<6);
  M=2 -> k=3, Q=8 (2^2=4<6<=8), symbolic penalty log2(8/6)=log2(4/3), and
  `ceil_log2(6)=ceil_log2(8)=3` so the fixed-length integer bit penalty is 0
  (no fractional log2 is used as integer evidence, consistent with Revision 2
  clause 3). The n=4 partition/star enumeration confirms the cut product,
  exact-root and min-sum bounds and `min_product_cap`; chain id4 enumeration is
  unique with comm_product 16 (2 edges) and 64 (3 edges); serial id2 o id2
  gives depth 2/edges 2/comm_product 4 vs direct 1/1/2; parallel id2 x id2
  combine equals `combine_parallel` (q=4); tagged direct sum q=6 < parallel
  q=9 (ceil bits 3<4); independent k-copy products are q^k; XOR broadcast is
  2*2^k (edges k+1) vs edge-charged 4^k (edges 2k); shared-prefix local table
  is T0+kT1 (T0=4, T1=2).
* **CA recovery (`R19CA-02..10`)**: n=5 P/Q local window determinism and edge
  counts 15/25; n=8 P/Q window edge counts 24/56; causal cones n=7 (r=2, 5
  cells) and n=11 (r=3, 7 cells). For all 38 n<=60 with 3 not dividing n:
  P*Q=1, closed-form Q, weight 2k+1, rho(P)=1, rho(Q)=floor((n-1)/2),
  P=Q iff n=4; all-unit-decimation uncertainty inequality saturated, chain
  Lambda<=R_tw<=R_circ<=rho, R_circ(P)=R_tw(P)=1,
  R_circ(Q)=R_tw(Q)=Lambda(Q)=floor((n-1)/3). Exact orders for all 27 n<=43:
  recurrence holds, attainment set {4,5,8,16,32} (n=5 and every 2^A, A>=2),
  no odd n in [7,43] within 3 not dividing n, max ratio 14563/9 at n=37.
  Product-box `2 sum rho_i + k` matches all 36 box-DP rows; single box layer
  strictly exceeds the axis split; min depth under budget 3d is exactly d for
  d=2..5 (ratio d/1); four product tori match; |S_4|=|AGL(2,2)|=24.
* **Cybernetics (`R19CYB-02..10`)**: Helly witness (tau=2, 8 full policies,
  4/5 admissible partitions); all scanned Ashby universes have 0 violations on
  column-injective tables; tight witness V_O*V_R=4; failure witnesses
  (constant table 1<4, restricted actuator, partial observation) and exact
  behavior corollary reproduced; 4096-frame universe fully reproduced
  (2352 open = 2352 history, memoryless 2256, belief DP agrees 4096/4096);
  probe/memory/adaptation example counts reproduced; 64-model family census
  reproduced; stored unrolled-DAG class-count sums 18/26/15/15 and ceil-bit
  sums 5/8/2/2 re-derived from the stored edge tables.
* **Prior art (`R19AUD-02..16`)**: 27 sources, 9 search ids, 31 fetch records
  (22 primary incl. one empty-text, 6 background batches, 3 failed/aborted);
  all quote hashes and all 27 canonical record hashes recompute; metadata
  complete; DOI prefixes well-formed; five metadata spot checks pass.

---

## 3. Verdict ledger

The machine verdict ledger is `results.json["verdict_ledger"]` with **50
entries** (all committed target claims across the four lanes). Each entry
names the target claim id, lane, verdict class and an audit note. Summary:

| lane | claims | verdict summary |
|---|---:|---|
| `round19_resource` | 9 | 8 confirmed by independent recomputation; `R19RES-04` confirmed with accounting caveat (D3); `R19RES-01` carries the naming note (D5) |
| `round19_ca_recovery` | 13 | 9 confirmed by independent recomputation; 4 scope/provenance claims confirmed by text review; notes on proof prose (D7), terminology (D6), recovered-not-rerun closure/nonlinear pins |
| `round19_cybernetics` | 12 | 6 confirmed by independent recomputation; 4 scope/text reviewed; `R19CYB-07` and `R19CYB-08` confirmed with claim-text denominator discrepancies (D1, D2) |
| `round19_prior_art` | 16 | spot-checked hashes/counts/witnesses/scope; no mismatch |

**No committed target claim is refuted.** Every recomputed numerical or
structural central claim reproduces; the findings below are precision
(remediation) issues.

---

## 4. Discrepancy register (concrete remediation)

Full records with evidence are in `results.json["discrepancy_register"]`.
Summary (11 entries):

* **D1 (minor, cybernetics `R19CYB-07`)**: claim text says "1 of 4
  full-history T=2 strategies wins"; exact enumeration has 8 total
  (a0 in A=2 times sigma1: Y->A = 4), 1 winning. *Remediation*: change to
  "1 of 8" and record `history_strategy_total=8` in `results.json`. No
  mathematical result changes.
* **D2 (minor, cybernetics `R19CYB-08`)**: claim/notes say "0/256 m=1
  controllers win"; the m=1 controller class has A^(m*Y)*m^(m*Y)=4*1=4
  elements, all losing (equivalent to the 4 memoryless policies). The 256
  denominator belongs to m=2 (24 winning). *Remediation*: correct to "0/4
  m=1 controllers"; optionally add the m=1 enumeration record.
* **D3 (moderate, resource `R19RES-04`/T5)**: composed vector for
  id2 o id2 is depth=2, edges=2, source_edges=1, internal_vertices=0. In the
  strict BRIEF graph signature a depth-2 chain with one source edge has one
  intermediate vertex; the lane implicitly treats the R1-output/R2-input
  splice as an uncharged boundary. *Remediation*: declare the uncharged-splice
  convention in T5 or report internal_vertices=1; the strict suboptimality
  inequalities (2/2/4 vs 1/1/2) are unaffected.
* **D4 (minor, resource `R19RES-03`)**: JSON `min_sum_classes=5` at M=6 is
  the min over any edge count via the (2,3) star, while notes list sum=5 only
  for M=3. *Remediation*: state per-field optimization semantics (k_min,
  min_product and min_sum may use different edge counts).
* **D5 (minor, resource `R19RES-01..03` naming)**: lane uses "finite
  deterministic spacetime networks" for the static BASE DAG; Revision 2
  clause 1 reserves "spacetime" for declared layered/time-unrolling semantics.
  *Remediation*: use "finite deterministic acyclic message network" or
  declare the line/space semantics explicitly. No mathematics changes.
* **D6 (informational, CA `R19CA-06/08`)**: no symbol `rho_rect` exists in
  the lane; circular `rho`, layout-minimized `R_circ`/`R_tw`, `Lambda` and
  product-box radii `rho_i` were audited instead. `R19CA-08`'s "no odd n in
  [7,43]" is implicitly within 3 not dividing n. *Remediation*: define or
  drop `rho_rect`; add the declared regime qualifier.
* **D7 (minor, CA `R19CA-03` proof prose)**: the recorded proof of
  `Omega_min=N(2 sum rho_i+k)` contains an exploratory self-correction
  passage before the correct inequality. *Remediation*: replace with the
  clean expansion argument `prod_i(1+2u_i) >= 1+2 sum u_i+4 C(r,2) >=
  2 sum u_i+r`.
* **D8 (blocker for integration; coordinator-owned)**: this lane cannot edit
  root tools; `tools/build_claims.py` (ID_PREFIX/LEDGERS) and
  `tools/reproduce.sh` do not yet list `round19_applied_audit` (`R19AAUD-`).
  `tools/verify_manifests.py` `verify_round19` already globs
  `experiments/round19_*/manifest.json` and verifies this manifest.
  *Remediation*: coordinator adds the ledger prefix/entry and runner line,
  then runs `verify_manifests.py` and `build_claims.py`.
* **D9 (informational, prior art / brief)**: Revision 2 addresses the
  audit-time specification faults and the prior-art notes preserve the
  historical findings; no action beyond D5.
* **D10 (informational, prior art `R19AUD-02`)**: no mismatch found; all 27
  source records, 9 search ids, 31 fetch records (22/6/3 accounting), 50 quote
  hashes, 27 canonical record hashes, metadata completeness, DOI prefixes and
  five metadata spot checks pass. No remediation required.
* **D11 (informational, cybernetics `R19CYB-10`)**: `D2_A2_Z2`
  `ashby_strategy_cases=64` counts all 16 tables x 4 strategies, while the
  reported 12 equalities and 0 violations are over the 4 column-injective
  tables (16 cases; all-table scan has 32 equalities and 16 violations on
  non-column-injective tables). *Remediation*: split the field into
  col-injective and all-table counts (the `D=3,A=3,Z=3` 5832 case is
  consistent col-injective accounting).

---

## 5. Revision 2, scope and manuscript review

* `ROUND19_BRIEF.md` Revision 2 is present with all normative clauses:
  acyclic message-network naming and time-unrolling semantics, empty meet =
  universal relation (`top`), integer class capacities with `ceil(log2)`
  fixed-length bits and no fractional log as integer evidence, free fanout and
  uncharged-boundary/topology conventions, cost-preserving relaxation with
  `Delta >= 0`, classical prior-art anchors, three scope tiers and
  first-theorem map, no-overclaim, and preservation of Rounds 1-18 results and
  open problems.
* Per-lane scan confirms declared layers/time-unrolling (CA, cybernetics),
  empty-meet/top declarations (prior art, foundation context), integer ceiling
  bits (resource, cybernetics), prior-art anchor ledgers and explicit caps.
  The only naming divergence is the resource lane's "spacetime" base name
  (D5).
* Overclaim keyword scan ("unification", "completed theory", "new algebra",
  "quantum", "biological", "agency", "omega", "novelty", "priority", etc.)
  yields only negation-context occurrences (explicit non-claim disclaimers and
  the prior-art critique register); zero non-negated suspicious occurrences in
  the target claims/notes.
* **Manuscript/CA scope**: `manuscript_cellular_spacetime.md` is the
  Round-18 extracted CA manuscript (base `c90de8a`, ring `n>=5`) with
  fixed-layout communication `3n` vs `n(2 floor((n-1)/2)+1)`, `rho_circ` `1`
  vs `floor((n-1)/3)`, and an explicit caveat that layout-minimized
  communication ratio is only linear. The Round-19 CA lane reproduces these
  values and caveats, extends the formula to `n>=4` with the degenerate `n=4`
  row (`P_4=Q_4`) handled explicitly, and promotes nothing beyond the
  manuscript or its finite caps. `rho_rect` is not a manuscript symbol.
* **Caps vs analytic proofs**: bounded recomputations stay inside declared
  caps; all target all-`n` claims cite analytic proofs and keep open items
  explicit (`ord(P_n)` odd-n classification, unbounded ratio equivalence,
  nonlinear radius-one depth, n=11 nonlinear depth interval, n=10 closure
  recovered as text, non-product masks, combined constrained DAG regions).
  No finite scan is promoted to an asymptotic theorem.

## 6. Residual risks and limits

* The audit is a **sampling + central-claim recomputation**: it recomputes the
  representative central claims named in the task, all one-shot Ashby
  universes, the 4096-frame interactive universe and the n<=43 order table,
  but does not re-run every target certificate (e.g., exhaustive cut-lambda
  spectra 1022/16382, 320 Gram spots, 2-block closure BFS sizes, HSMR/GMRT
  PDF re-fetch).
* Target primary texts were not re-fetched here; prior-art provenance is
  audited through recomputed quote/record hashes and metadata completeness,
  plus five metadata spot checks.
* Target all-`n` analytic proofs were reviewed for scope and status
  discipline; the CA proof prose issue D7 and resource naming D5 should be
  fixed before manuscript promotion.
* Integration of this lane's claim ledger and runner into root tools is
  coordinator-owned (D8).
